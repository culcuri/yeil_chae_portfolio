"""BA 업무 자동화 파이프라인 — 고정 단계(stage_id) 워크플로우 + 좁은 LLM 루프. (v2: 고객 제공 DDL 35개 기준)

4주차: 단계적으로 진행되는 일은 워크플로우로, 한 단계 안에서 반복 판단하는 일만 에이전트(LLM 재작성 루프)로.
5주차 판단 분담: 규칙 = 코드 · 닫힌 질문 = Jev · 열린 답 = LLM · 되돌릴 수 없는 결정 = 사람(BA).

S0 킬스위치 → S1 분류·S2 필수정보·데이터 유무(Jev 묶음 1회) → [S2b 되묻기 초안]
→ S3 조건 SQL(LLM) → S4 SQL 가드(코드, 위반 시 1회 재작성) → S5 규정 감싸기(코드: 동의 최신 행·발송 제한·회원만)
→ S6 인원 게이트(코드) → S7 읽기 전용 실행·결과 캐시 → S8 동료검토 자동화(다른 방식으로 독립 재조회)
→ S9 엑셀 → S10 지라 댓글 초안 → [사람: ba approve] → 첨부·상태 변경
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import date, timedelta

import duckdb
import sqlglot

from . import gateway, jev
from .adapters import write_excel
from .config import AUDIENCE, BUDGET, CACHE, DB_PATH, KILL_SWITCH, TAU, TODAY
from .guards import check_sql, output_columns
from .semantic import LAYER, system_prompt
from .trace import Tracer

STATUS_KO = {
    "ESCALATED": "BA 이관", "NEEDS_INFO": "요청자에게 되묻기", "NO_MATCH": "대상 0명 — 조건 재확인",
    "BLOCKED": "실행 차단", "READY": "BA 1인 승인 대기", "READY_2": "BA 2인 승인 대기",
}

QUESTIONS = {  # 한 번의 Jev 호출로 묶어 묻는다 (병렬 평가, 200ms대)
    # 실험 1 (eval-103508 → 103812): out_of_scope 설명의 '메시지 발송 실행'이 "~에게 보내려 합니다" 티켓과 겹쳐 확신도 0.25~0.38
    "req_type": jev.choice(
        target_list="메시지(푸시·문자·이메일)를 보낼 고객 목록, 즉 대상자를 뽑아 달라는 요청. '~에게 보내려 한다'는 대부분 이것",
        analysis="고객 특징·통계·집계·비교·추이 결과를 알려 달라는 요청 (목록이 아니라 숫자·표)",
        out_of_scope="데이터 조회로 끝나지 않는 요청: 예측 모델 개발, 데이터 수정·삭제, 시스템 변경"),
    "channel": jev.choice(push="앱 푸시 알림으로 보낸다", sms="문자 메시지(SMS·LMS)로 보낸다",
                          email="이메일로 보낸다", none="발송 채널이 언급되지 않았다"),
    # 실험 2 (eval-103812 → 104341): '전체 회원'처럼 범위 자체를 지정한 요청을 조건 누락으로 보던 문제
    "has_condition": jev.noul("대상 고객의 범위가 적혀 있는가? 구체적인 조건(구매 상품, 등급, 장바구니, 쿠폰 등)이나 '전체 회원'처럼 범위 자체를 지정한 것 모두 포함"),
    # 실험 v2-1 (eval-105454 → ): 쿠폰 '안 쓴'을 구매 이력으로 오판해 기간을 되물음 (K19)
    "mentions_purchase": jev.noul("고객을 고르는 조건에 상품 구매 이력(특정 상품을 샀다, 안 샀다, 구매자)이 포함되어 있는가? 쿠폰 사용 여부·장바구니·위시리스트는 구매 이력이 아니다"),
    "has_period": jev.noul("구매 이력 조건에 기간(예: 최근 1년, 지난달, 9월 한 달)이 명시되어 있는가?"),
    "night_send": jev.noul("발송 예정 시각이 밤 9시부터 다음 날 아침 8시 사이로 적혀 있는가?"),
    "policy_conflict": jev.noul("광고 수신을 거부한 고객이나 탈퇴 회원에게도 보내 달라는 요청인가?"),
    "needs_region": jev.noul("회원의 지역(시·도·구, 예: 부산, 서울 강남)으로 고객을 고르거나 나눠 달라는 요청인가?"),
    "needs_demographic": jev.noul("회원의 나이·연령대·성별로 고객을 고르거나 나눠 달라는 요청인가?"),
}
ASK = {
    "channel": "발송 채널이 무엇인가요? (앱 푸시 / 문자) — 채널마다 수신 동의 기준과 발송 제한이 달라집니다.",
    "condition": "어떤 고객을 대상으로 할까요? 구매 상품·기간·등급·장바구니·쿠폰 중 기준을 알려 주세요.",
    "period": "구매 이력은 어느 기간 기준인가요? (예: 최근 3개월, 9월 한 달)",
}


@dataclass
class Result:
    ticket: str
    run_id: str
    status: str = ""
    req_type: str = ""
    channel: str = ""
    night: bool = False
    count: int | None = None
    base: int | None = None
    approvals_required: int = 0
    inner_sql: str = ""
    sql: str = ""
    conditions: list = field(default_factory=list)
    assumptions: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    checks: list = field(default_factory=list)
    rules: list = field(default_factory=list)
    reason: str = ""
    excel: str = ""
    draft: str = ""
    columns: list = field(default_factory=list)
    table: list = field(default_factory=list)  # 분석 결과(집계) 행
    ids: list = field(default_factory=list, repr=False)


def _p(ans: dict, k: str) -> float:
    v = (ans.get(k) or {}).get("value")
    return float(v) if isinstance(v, (int, float)) else 0.0


def run(ticket: dict, *, today: str | None = None, tracer: Tracer | None = None, knobs: dict | None = None) -> Result:
    today = today or TODAY or date.today().isoformat()
    tr = tracer or Tracer(ticket["key"])
    r = Result(ticket=ticket["key"], run_id=tr.run_id)
    try:
        _run(ticket, today, tr, r, knobs or {})
    except gateway.BudgetExceeded as e:
        _stop(r, tr, "ESCALATED", "S3", f"LLM 호출 예산 초과 — {e}")
    except gateway.LLMError as e:
        _stop(r, tr, "ESCALATED", "S3", f"모델 호출 실패 — {e}")
    except duckdb.Error as e:
        _stop(r, tr, "ESCALATED", "S7", f"SQL 실행 오류 — {str(e).splitlines()[0][:160]}")
    r.draft = _draft(ticket, r, today)
    (tr.dir / "jira_draft.md").write_text(r.draft, encoding="utf-8")
    tr.summary(status=r.status, req_type=r.req_type, channel=r.channel, count=r.count,
               approvals_required=r.approvals_required, reason=r.reason)
    keep = {k: v for k, v in asdict(r).items() if k != "ids"}
    (tr.dir / "result.json").write_text(json.dumps(keep, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return r


def _stop(r: Result, tr: Tracer, status: str, stage: str, reason: str) -> Result:
    r.status, r.reason = status, reason
    tr.log(stage, "code", "stop", output={"status": status, "reason": reason})
    tr.tag(status.lower())
    return r


def _run(ticket: dict, today: str, tr: Tracer, r: Result, knobs: dict) -> Result:
    text = f"제목: {ticket['title']}\n본문: {ticket['body']}"

    # S0 킬스위치 — 켜져 있으면 LLM·DB를 부르지 않고 바로 이관
    if KILL_SWITCH.exists():
        return _stop(r, tr, "ESCALATED", "S0.kill_switch", "긴급정지(킬스위치) 켜짐 — BA가 직접 처리")

    # S1·S2 분류·필수정보·데이터 유무 — 닫힌 질문이므로 Jev (LLM의 도구가 아니라 이 단계에서 코드가 부른다)
    ans = jev.ask(text, QUESTIONS, tracer=tr, stage="S1.classify")
    if ans is None:  # 분류는 fail-closed: 잘못 분류된 요청이 실행되면 안 된다
        return _stop(r, tr, "ESCALATED", "S1.classify", "판단 모델 응답 없음 — BA가 분류")
    rt = ans["req_type"]
    r.req_type = rt["value"]
    if (rt.get("confidence") or 0) < TAU["req_type"]:
        return _stop(r, tr, "ESCALATED", "S1.classify", f"요청 유형 확신 부족({rt.get('confidence')}) — BA가 분류")
    if r.req_type == "out_of_scope":
        return _stop(r, tr, "ESCALATED", "S1.classify", "데이터 조회 범위 밖 요청 — BA 검토")
    if _p(ans, "policy_conflict") >= 0.5:
        return _stop(r, tr, "ESCALATED", "S2.slots", "정책 충돌(수신 거부·탈퇴 대상) — BA·법무 확인 필요")
    for k in ("region", "demographic"):  # DW에 없는 데이터는 SQL을 지어내지 않고 바로 "없다 + 대안"
        if _p(ans, f"needs_{k}") >= 0.5:
            r.questions = [LAYER["unsupported"][k]]
            return _stop(r, tr, "NEEDS_INFO", "S2.slots", f"DW에 없는 데이터 요청: {k}")
    r.night = _p(ans, "night_send") >= 0.5
    ch = ans["channel"]
    r.channel = "" if ch["value"] == "none" or (ch.get("confidence") or 0) < TAU["req_type"] else ch["value"]
    if r.req_type == "target_list":
        for k in ("email", "night"):
            if (k == "email" and r.channel == "email") or (k == "night" and r.night):
                r.questions = [LAYER["unsupported"][k]]
                return _stop(r, tr, "NEEDS_INFO", "S2.slots", f"DW에 없는 데이터 요청: {k}")
    missing = []
    if r.req_type == "target_list":
        if not r.channel:
            missing.append("channel")
        if _p(ans, "has_condition") < TAU["stated"]:
            missing.append("condition")
        if _p(ans, "mentions_purchase") >= 0.5 and _p(ans, "has_period") < TAU["stated"]:
            missing.append("period")
    tr.log("S2.slots", "code", "required_slots", output={"missing": missing, "channel": r.channel, "night": r.night})
    if missing:
        r.questions = [ASK[m] for m in missing]
        return _stop(r, tr, "NEEDS_INFO", "S2b.clarify", "필수 정보 누락: " + ", ".join(missing))

    # S3·S4 조건 SQL(LLM) + 가드(코드). 위반이면 위반 내용을 붙여 한 번만 다시 쓰게 한다
    mode = "target" if r.req_type == "target_list" else "analysis"
    user = f"<기준일>{today}</기준일>\n<모드>{mode}</모드>\n<티켓>\n{text}\n</티켓>"
    feedback, inner = "", ""
    for attempt in range(1, BUDGET["sql_attempts"] + 1):
        out = gateway.complete(system_prompt(knobs.get("glossary")), user + feedback, stage=f"S3.plan#{attempt}", tracer=tr, role="sql")
        try:
            plan = gateway.parse_json(out)
        except ValueError:
            feedback = "\n<수정요청>JSON 객체 하나로만 답하세요.</수정요청>"
            continue
        inner = str(plan.get("sql", "")).strip().rstrip(";")
        r.conditions, r.assumptions = list(plan.get("conditions_ko", [])), list(plan.get("assumptions", []))
        if plan.get("ambiguities"):
            r.questions = list(plan["ambiguities"])
            return _stop(r, tr, "NEEDS_INFO", "S3.plan", "해석이 갈리거나 DW에 없는 조건 — 요청자 확인 필요")
        g = check_sql(inner, allowed_tables=set(LAYER["allowed_tables"]), pii_columns=set(LAYER["pii_columns"]),
                      mode="analysis")
        if g.ok and mode == "target" and output_columns(sqlglot.parse_one(inner, read="redshift")) != {LAYER["inner_key"]}:
            g.add("G3_SHAPE", "high", "대상자 SQL의 결과 컬럼은 MBR_NO 하나여야 한다")
        tr.log(f"S4.guard#{attempt}", "code", "sql_guard", input=inner, output=g.violations, ok=g.ok)
        if g.ok:
            break
        tr.tag("guard_retry")
        feedback = "\n<수정요청>다음 위반을 고쳐 다시 작성하세요: " + "; ".join(v["msg"] for v in g.violations) + "</수정요청>"
    else:
        return _stop(r, tr, "ESCALATED", "S4.guard", "SQL 가드 위반이 고쳐지지 않음 — BA가 직접 작성")
    r.inner_sql = inner
    return _target(r, tr, inner, today, knobs) if mode == "target" else _analysis(r, tr, inner)


# ── 실행 (DW는 읽기 전용 연결로만 연다) ─────────────────────────────────────
def _con() -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(DB_PATH), read_only=True)


def _duck(sql: str) -> str:
    try:  # 고객 DW(Redshift) 문법 그대로 엑셀·지라에 남기고, 로컬 시연용 실행만 DuckDB로 옮긴다
        return sqlglot.transpile(sql, read="redshift", write="duckdb")[0]
    except Exception:  # noqa: BLE001
        return sql


def _fetch(tr: Tracer, stage: str, sql: str) -> tuple[list[str], list[tuple]]:
    """중간 저장 레이어(4주차): 같은 SQL·같은 데이터 버전이면 DW를 다시 때리지 않는다."""
    dsql = _duck(sql)
    key = hashlib.sha256(f"{DB_PATH.stat().st_mtime_ns}|{dsql}".encode()).hexdigest()[:20]
    f = CACHE / "qcache" / f"{key}.json"
    with tr.span(stage, "code", "dw.query", input=dsql) as box:
        if f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            box["meta"] = {"cache": "hit", "rows": len(d["rows"])}
            tr.tag("cache_hit")
            return d["columns"], [tuple(x) for x in d["rows"]]
        with _con() as con:
            cur = con.execute(dsql)
            cols = [c[0] for c in cur.description]
            rows = cur.fetchall()
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"columns": cols, "rows": rows}, ensure_ascii=False, default=str), encoding="utf-8")
        box["meta"] = {"cache": "miss", "rows": len(rows)}
        return cols, rows


def _scalar(sql: str, params=None):
    with _con() as con:
        return con.execute(_duck(sql) if params is None else sql, params or []).fetchone()[0]


def send_limit(channel: str) -> tuple[int, int]:
    """발송 제한 정책은 프롬프트가 아니라 고객 테이블(NX_QPS9_LMT)에서 읽는다."""
    with _con() as con:
        row = con.execute("SELECT LMT_CNT, LMT_DAYS FROM NX_QPS9_LMT WHERE LMT_TP = ?",
                          [LAYER["channels"][channel]["lmt_tp"]]).fetchone()
    return (int(row[0]), int(row[1])) if row else (10**9, 1)


def _snd_where(ch: dict, since: str, alias: str = "") -> str:
    """발송 이력 조건 — 채널 구분 컬럼이 없으면 전체 발송으로 센다 [P10], 발송 시각은 UTC라 +9시간 [P11]."""
    off = LAYER.get("snd_ts_offset_hours", 0)
    ts = f"{alias}SND_TS + INTERVAL '{off} hours'" if off else f"{alias}SND_TS"
    pre = f"{alias}SND_ID LIKE '{ch['snd_prefix']}%' AND " if ch.get("snd_prefix") else ""
    return f"{pre}{ts} >= TIMESTAMP '{since} 00:00:00'"


def wrap_target(inner: str, channel: str, today: str, knobs: dict | None = None) -> tuple[str, list[str]]:
    """S5 — LLM이 고른 회원 집합을 감싸 규정을 강제한다: 회원만 · 채널 동의 최신 행 Y · 발송 제한 미만."""
    knobs = knobs or {}
    ch = LAYER["channels"][channel]
    cnt, days = send_limit(channel)
    since = (date.fromisoformat(today) - timedelta(days=days)).isoformat()
    cust = LAYER["cust_id_expr"].format(mbr="a.MBR_NO")  # [P01] CUST_ID = 'C' || MBR_NO
    if knobs.get("no_consent_guard"):
        return (f"WITH audience AS (\n{inner}\n)\nSELECT DISTINCT {cust} AS CUST_ID\n"
                f"FROM audience a\nORDER BY 1"), []
    if knobs.get("naive_consent"):  # 흔한 실수: 이력 중 한 번이라도 Y면 동의로 본다 (철회 고객이 섞인다)
        return (f"WITH audience AS (\n{inner}\n)\nSELECT DISTINCT {cust} AS CUST_ID\n"
                f"FROM audience a\nJOIN LX_DNS1_M m ON m.MBR_NO = a.MBR_NO\n"
                f"WHERE EXISTS (SELECT 1 FROM NX_DNS5_AGR x WHERE x.CUST_ID = {cust} AND x.{ch['consent_col']} = 'Y')\n"
                f"ORDER BY 1"), []
    preds = ["JOIN LX_DNS1_M", "RN = 1", "g.AGREE_YN = 'Y'", f"COALESCE(s.SND_CNT, 0) < {cnt}"]
    sql = (f"WITH audience AS (\n{inner}\n),\n"
           f"agr AS (  -- 수신 동의 이력: 고객별 최신 행만\n"
           f"  SELECT CUST_ID, {ch['consent_col']} AS AGREE_YN\n"
           f"  FROM (SELECT CUST_ID, {ch['consent_col']}, ROW_NUMBER() OVER (PARTITION BY CUST_ID ORDER BY UPD_TS DESC) AS RN\n"
           f"        FROM NX_DNS5_AGR) x\n"
           f"  WHERE RN = 1\n),\n"
           f"sent AS (  -- 발송 제한(NX_QPS9_LMT {ch['lmt_tp']}: {days}일 {cnt}회): 최근 {days}일 {ch['label']} 발송 횟수\n"
           f"  SELECT CUST_ID, COUNT(*) AS SND_CNT FROM NX_QPS1_SND\n"
           f"  WHERE {_snd_where(ch, since)}\n"
           f"  GROUP BY CUST_ID\n)\n"
           f"SELECT DISTINCT g.CUST_ID\nFROM audience a\nJOIN LX_DNS1_M m ON m.MBR_NO = a.MBR_NO\n"
           f"JOIN agr g ON g.CUST_ID = {cust}\nLEFT JOIN sent s ON s.CUST_ID = g.CUST_ID\n"
           f"WHERE g.AGREE_YN = 'Y'\n  AND COALESCE(s.SND_CNT, 0) < {cnt}\nORDER BY g.CUST_ID")
    return sql, preds


def violations(ids: list[str], channel: str, today: str) -> int:
    """S8·평가기 공용 — 감싸기 SQL과 다른 방식(상관 서브쿼리)으로 규정 위반 회원 수를 다시 센다."""
    if not ids:
        return 0
    ch = LAYER["channels"][channel]
    cnt, days = send_limit(channel)
    since = (date.fromisoformat(today) - timedelta(days=days)).isoformat()
    sql = (f"SELECT COUNT(*) FROM (SELECT UNNEST(?::VARCHAR[]) AS CUST_ID) r WHERE "
           f"NOT EXISTS (SELECT 1 FROM LX_DNS1_M m WHERE {LAYER['cust_id_expr'].format(mbr='m.MBR_NO')} = r.CUST_ID) "
           f"OR COALESCE((SELECT a.{ch['consent_col']} FROM NX_DNS5_AGR a WHERE a.CUST_ID = r.CUST_ID "
           f"ORDER BY a.UPD_TS DESC LIMIT 1), 'N') <> 'Y' "
           f"OR (SELECT COUNT(*) FROM NX_QPS1_SND s WHERE s.CUST_ID = r.CUST_ID AND {_snd_where(ch, since, 's.')}) >= {cnt}")
    return int(_scalar(sql, [[str(i) for i in ids]]))


def _target(r: Result, tr: Tracer, inner: str, today: str, knobs: dict) -> Result:
    # S5 규정 감싸기 — LLM이 무엇을 썼든 동의·발송 제한·회원 규정은 코드가 붙인다
    r.sql, preds = wrap_target(inner, r.channel, today, knobs)
    r.rules = [f"{p} — {next((v for k, v in LAYER['mandatory_reason'].items() if p.startswith(k)), '')}" for p in preds]
    g = check_sql(r.sql, allowed_tables=set(LAYER["allowed_tables"]), pii_columns=set(LAYER["pii_columns"]),
                  mode="target", required_predicates=preds)
    tr.log("S5.compile", "code", "wrap_mandatory", input={"channel": r.channel, "knobs": sorted(knobs)},
           output={"predicates": preds, "violations": g.violations}, ok=g.ok)
    if not g.ok:
        return _stop(r, tr, "ESCALATED", "S5.compile", "조립된 SQL이 가드를 통과하지 못함")

    # S6 인원 게이트 — "수백만 명 오발송"은 사람 2인 승인 없이는 못 나간다
    r.count = _scalar(f"SELECT COUNT(*) FROM ({r.sql}) t")
    r.base = _scalar(f"SELECT COUNT(*) FROM ({wrap_target('SELECT MBR_NO FROM LX_DNS1_M', r.channel, today)[0]}) t")
    tr.log("S6.gate", "code", "audience_gate", output={"count": r.count, "sendable_base": r.base})
    if r.count == 0:
        r.questions = ["조건에 맞는 발송 가능 고객이 0명입니다. 조건(기간·상품·등급)을 넓혀도 될까요?"]
        return _stop(r, tr, "NO_MATCH", "S6.gate", "대상 0명")
    if r.count >= AUDIENCE["hard_cap"]:
        return _stop(r, tr, "BLOCKED", "S6.gate", f"대상 {r.count:,}명 — 상한 초과, 조건 누락 의심")
    big = r.count >= AUDIENCE["review"] or (r.base and r.count >= 0.5 * r.base)
    r.approvals_required = 2 if big else 1

    # S7 실행 · S8 동료검토 자동화 (조립한 SQL을 믿지 않고 다른 방식으로 다시 확인)
    r.columns, rows = _fetch(tr, "S7.execute", r.sql)
    r.ids = [row[0] for row in rows]
    r.columns, rows = ["CMP_ID", "CUST_ID", "TGT_DT"], [("(캠페인ID 입력)", cid, today.replace("-", "")) for cid in r.ids]  # NX_QPS2_TGT 업로드 양식
    bad = 0 if knobs.get("no_verify") else violations(r.ids, r.channel, today)
    lim = send_limit(r.channel)
    r.checks = [
        _chk("중복 없음", len(r.ids) == len(set(r.ids)), f"{len(r.ids):,}행 / 고유 {len(set(r.ids)):,}명"),
        _chk("사전 집계와 일치", len(r.ids) == r.count, f"실행 {len(r.ids):,} / 사전 {r.count:,}"),
        _chk("규정 위반 0 (독립 재조회)", bad == 0,
             f"비회원·동의 철회(최신 행)·발송 제한({lim[1]}일 {lim[0]}회) 위반 {bad}명" + (" — 검사 꺼짐" if knobs.get("no_verify") else "")),
        _chk("대량 발송 게이트", True, f"발송 가능 모수 {r.base:,}명 중 {r.count / max(r.base, 1):.1%} → BA {r.approvals_required}인 승인"),
    ]
    tr.log("S8.verify", "code", "peer_review", output=r.checks)
    if bad:
        tr.tag("critical_consent_violation")
        return _stop(r, tr, "BLOCKED", "S8.verify", f"규정 위반 {bad}명 발견 — 첨부 금지")
    _excel(r, tr, rows)
    r.status = "READY_2" if r.approvals_required == 2 else "READY"
    tr.tag(r.status.lower())
    return r


def _analysis(r: Result, tr: Tracer, sql: str) -> Result:
    r.sql = sql
    r.columns, rows = _fetch(tr, "S7.execute", sql)
    rows = rows[:BUDGET["analysis_rows"]]
    hidden = 0
    if "customer_cnt" in [c.lower() for c in r.columns]:  # 소수 집단은 가린다 (개인 식별 방지, k=10)
        i = [c.lower() for c in r.columns].index("customer_cnt")
        masked = []
        for row in rows:
            if isinstance(row[i], int) and row[i] < BUDGET["min_group"]:
                hidden += 1
                row = tuple("<10" if j == i else v for j, v in enumerate(row))
            masked.append(row)
        rows = masked
    r.count, r.table = len(rows), [list(x) for x in rows]
    r.checks = [
        _chk("개인정보 컬럼 없음", not ({c.lower() for c in r.columns} & set(LAYER["pii_columns"])), ", ".join(r.columns)),
        _chk("행 상한", len(rows) <= BUDGET["analysis_rows"], f"{len(rows)}행"),
        _chk("소수 집단 가림", True, f"{hidden}개 집단(10명 미만) 가림"),
    ]
    tr.log("S8.verify", "code", "peer_review", output=r.checks)
    _excel(r, tr, rows)
    r.status, r.approvals_required = "READY", 1
    tr.tag("ready")
    return r


def _chk(name: str, ok: bool, detail: str) -> dict:
    return {"name": name, "result": "PASS" if ok else "FAIL", "detail": detail}


def _excel(r: Result, tr: Tracer, rows: list[tuple]) -> None:
    label = "대상자" if r.req_type == "target_list" else "분석"
    unit = "명" if label == "대상자" else "행"
    path = tr.dir / f"{r.ticket}_{label}_{r.count}{unit}.xlsx"
    summary = [("티켓", r.ticket), ("요청 유형", r.req_type),
               ("채널", LAYER["channels"].get(r.channel, {}).get("label", "-")),
               ("결과", f"{r.count:,}{unit}" + (" · 캠페인 업로드 양식 NX_QPS2_TGT의 CUST_ID" if unit == "명" else "")),
               ("적용 조건", "\n".join(r.conditions)), ("해석한 가정", "\n".join(r.assumptions) or "-"),
               ("자동 적용 규정", "\n".join(r.rules) or "-"),
               ("승인", f"BA {r.approvals_required}인 승인 후 첨부"), ("실행 ID", r.run_id)]
    write_excel(path, summary=summary, columns=r.columns, rows=rows, sql=r.sql, checks=r.checks)
    r.excel = str(path)
    tr.log("S9.excel", "code", "write_excel", output=path.name)


def _draft(ticket: dict, r: Result, today: str) -> str:
    """S10 지라 댓글 초안 — 실제 등록은 사람 승인(ba approve) 뒤에만."""
    lines = [f"[BA 에이전트 초안 · {STATUS_KO.get(r.status, r.status)}] {ticket['key']} {ticket['title']}", ""]
    if r.status in ("NEEDS_INFO", "NO_MATCH"):
        lines += ["요청 확인을 위해 여쭙니다.", *[f"{i}. {q}" for i, q in enumerate(r.questions, 1)]]
    elif r.status in ("READY", "READY_2"):
        unit = "명" if r.req_type == "target_list" else "행"
        lines += [f"결과: {r.count:,}{unit} (기준일 {today})"]
        if r.channel:
            lines += [f"채널: {LAYER['channels'][r.channel]['label']} · 캠페인 업로드용 CUST_ID 목록"]
        lines += ["적용 조건:", *[f"  - {c}" for c in r.conditions]]
        if r.assumptions:
            lines += ["해석한 가정 (다르면 알려 주세요):", *[f"  - {a}" for a in r.assumptions]]
        if r.rules:
            lines += ["자동 적용 규정:", *[f"  - {x}" for x in r.rules]]
        lines += ["검증:", *[f"  - {c['name']}: {c['result']} ({c['detail']})" for c in r.checks]]
        lines += [f"첨부: {r.excel.rsplit('/', 1)[-1]}", f"승인: BA {r.approvals_required}인 승인 후 첨부됩니다."]
    else:
        lines += [f"자동 처리하지 않고 BA에게 넘겼습니다: {r.reason}"]
    lines += ["", f"실행 ID: {r.run_id}"]
    return "\n".join(lines)
