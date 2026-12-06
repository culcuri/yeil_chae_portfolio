"""현업 룰 편집 — "룰 같은 거 제가 직접 보고 고칠 수 있게 해 주세요" (INCIDENT ④).

업무 용어 정의(스킬의 <terms>)는 현업이 고친다. 고친 규칙은 골드셋을 통과해야만 적용된다:
후보 저장 → 골드셋 20건 재평가 → 기준선 대비 깨진 사례 0 · Critical 0 이면 [적용] → git 이력(되돌리기 가능).
수신 동의 · 발송 제한 · 회원만 · 대량 2인 승인은 잠금 — 법·정책이라 BA 리더·법무 승인과 ADR로만 바꾼다.
"""
from __future__ import annotations

import re
import subprocess
import threading
import time
import uuid
from pathlib import Path

from . import evaluate, pipeline, semantic
from .config import ROOT, RUNS, SEMANTIC
from .semantic import LAYER

GLOSSARY = SEMANTIC / "glossary.md"
CAND = SEMANTIC / "candidates"
TERMS = re.compile(r"(<terms>\n)(.*?)(\n</terms>)", re.S)
JOBS: dict[str, dict] = {}


def terms() -> str:
    return TERMS.search(GLOSSARY.read_text(encoding="utf-8")).group(2)


def locked() -> list[dict]:
    out = [{"rule": k, "why": v} for k, v in LAYER["mandatory_reason"].items()]
    for ch, meta in LAYER["channels"].items():
        cnt, days = pipeline.send_limit(ch)
        out.append({"rule": f"{meta['label']} 발송 제한 {days}일 {cnt}회", "why": "NX_QPS9_LMT 테이블에서 읽는다 — 정책 테이블이 바뀌면 자동 반영"})
    out.append({"rule": "대량 발송 2인 승인", "why": "발송 가능 모수 50% 이상 또는 5만 명 이상이면 BA 2명이 승인해야 첨부된다"})
    return out


def history(n: int = 8) -> list[str]:
    try:
        r = subprocess.run(["git", "log", "--format=%h · %ad · %s", "--date=format:%m-%d %H:%M", f"-n{n}", "--",
                            "semantic/glossary.md"], cwd=ROOT, capture_output=True, text=True)
    except FileNotFoundError:  # 서버리스(공개 데모)에는 git이 없다
        return ["(공개 데모 — 변경 이력은 발표자 PC의 git에 있습니다)"]
    return [x for x in r.stdout.splitlines() if x.strip()]


def _baseline() -> dict:
    """같은 시험지(같은 문제 ID 집합)로 돈 최신 기준선 — 증강 시험지 등 다른 시험지와 섞어 비교하지 않는다."""
    import json
    ids = {json.loads(x)["id"] for x in evaluate.GOLDEN.read_text(encoding="utf-8").splitlines() if x.strip()}
    reps = sorted((p for p in RUNS.glob("eval-*/report.json") if "-" not in p.parent.name[5:]),  # 손잡이 없는 기준선만
                  key=lambda p: p.stat().st_mtime, reverse=True)
    for p in reps:
        rep = json.loads(p.read_text(encoding="utf-8"))
        if {c["id"] for c in rep["cases"]} == ids:
            return {c["id"]: c["pass"] for c in rep["cases"]}
    return {}


def start_check(new_terms: str, by: str) -> str:
    text = GLOSSARY.read_text(encoding="utf-8")
    cand = TERMS.sub(lambda m: m.group(1) + new_terms.strip("\n") + m.group(3), text, count=1)
    CAND.mkdir(exist_ok=True)
    jid = time.strftime("%H%M%S") + "-" + uuid.uuid4().hex[:4]
    path = CAND / f"glossary_{jid}.md"
    path.write_text(cand, encoding="utf-8")
    JOBS[jid] = {"status": "running", "by": by or "현업", "path": str(path), "started": time.time(),
                 "changed": cand != text}

    def work() -> None:
        try:
            base = _baseline()
            rep = evaluate.main(knobs={"glossary": str(path)})
            new = {c["id"]: c["pass"] for c in rep["cases"]}
            broken = sorted(k for k, ok in base.items() if ok and not new.get(k))
            fixed = sorted(k for k, ok in new.items() if ok and not base.get(k))
            JOBS[jid].update(status="done", ok=not broken and rep["critical"] == 0, passed=rep["passed"],
                             total=rep["total"], critical=rep["critical"], broken=broken, fixed=fixed,
                             base_passed=sum(base.values()), tag=rep["tag"], sec=round(time.time() - JOBS[jid]["started"]))
        except Exception as e:  # noqa: BLE001 — 검증 실패는 적용 불가로 끝낸다
            JOBS[jid].update(status="done", ok=False, error=str(e)[:200])

    threading.Thread(target=work, daemon=True).start()
    return jid


def apply(jid: str, by: str) -> tuple[bool, str]:
    j = JOBS.get(jid)
    if not j or j.get("status") != "done" or not j.get("ok"):
        return False, "골드셋 검증을 통과한 변경만 적용할 수 있습니다."
    GLOSSARY.write_text(Path(j["path"]).read_text(encoding="utf-8"), encoding="utf-8")
    semantic.system_prompt.cache_clear()
    who = by or j["by"]
    subprocess.run(["git", "-c", f"user.name={who}", "-c", "user.email=ba@nuri.local", "commit", "-qm",
                    f"룰 변경({who}): 골드셋 {j['passed']}/{j['total']} · Critical 0 · 깨진 사례 0 · {j['tag']}",
                    "--", "semantic/glossary.md"], cwd=ROOT, capture_output=True)
    j["applied"] = True
    return True, f"적용 완료 — 변경 이력에 남았습니다 ({who})"
