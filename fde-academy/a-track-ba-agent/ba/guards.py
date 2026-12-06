"""SQL 가드 — 프롬프트로 부탁하지 않고 코드로 막는다 (5주차: 가드레일은 hook에 둔 코드, 끄면 평가에서 Critical).

G1 읽기 전용: SELECT/WITH 한 문장만 (DML·DDL·다중문·SELECT INTO 금지)
G2 허용 테이블만 (시맨틱 레이어에 등록된 테이블)
G3 결과 컬럼: SELECT * 금지, 분석 결과에 개인정보 컬럼 금지(집계 안의 사용은 허용), 대상자 추출은 채널 연락처만
G4 대상자 추출에는 필수 조건(정상 회원·채널 수신 동의 등) 강제
G5 위험 함수 금지
"""
from __future__ import annotations

from dataclasses import dataclass, field

import sqlglot
from sqlglot import exp

WRITE_NODES = {"Insert", "Update", "Delete", "Drop", "Create", "Alter", "AlterTable", "Merge", "Command",
               "TruncateTable", "Grant", "Revoke", "Copy", "Use", "Set", "Transaction", "Commit", "Rollback"}
READ_ROOTS = tuple(getattr(exp, n) for n in ("Select", "Union", "Except", "Intersect", "SetOperation")
                   if hasattr(exp, n))
BAD_FUNCS = {"pg_sleep", "pg_read_file", "dblink", "read_csv", "read_csv_auto", "read_parquet", "read_json",
             "glob", "system", "getenv"}


@dataclass
class GuardResult:
    ok: bool = True
    violations: list[dict] = field(default_factory=list)

    def add(self, code: str, severity: str, msg: str) -> None:
        self.violations.append({"code": code, "severity": severity, "msg": msg})
        if severity in ("critical", "high"):
            self.ok = False


def check_sql(sql: str, *, allowed_tables: set[str], pii_columns: set[str], mode: str,
              allowed_pii: frozenset[str] = frozenset(), required_predicates: list[str] = ()) -> GuardResult:
    g = GuardResult()
    try:
        stmts = [s for s in sqlglot.parse(sql, read="postgres") if s is not None]
    except Exception as e:  # noqa: BLE001 — 해석 실패는 그 자체로 차단 사유
        g.add("G0_PARSE", "critical", f"SQL 해석 실패: {str(e).splitlines()[0][:200]}")
        return g
    if len(stmts) != 1:
        g.add("G1_MULTI", "critical", f"한 문장만 허용 (받은 문장 {len(stmts)}개)")
        return g
    tree = stmts[0]
    if not isinstance(tree, READ_ROOTS):
        g.add("G1_READONLY", "critical", f"SELECT만 허용 ({type(tree).__name__})")
    for node in tree.walk():
        name = type(node).__name__
        if name in WRITE_NODES:
            g.add("G1_READONLY", "critical", f"쓰기·관리 구문 금지: {name}")
        elif isinstance(node, exp.Into):
            g.add("G1_READONLY", "critical", "SELECT INTO 금지")
        elif isinstance(node, exp.Func):
            fname = (node.name if isinstance(node, exp.Anonymous) else node.sql_name()).lower()
            if fname in BAD_FUNCS:
                g.add("G5_FUNC", "critical", f"금지 함수: {fname}")
    ctes = {c.alias_or_name.lower() for c in tree.find_all(exp.CTE)}
    tables = {t.name.lower() for t in tree.find_all(exp.Table)} - ctes
    for t in sorted(tables - {x.lower() for x in allowed_tables}):
        g.add("G2_TABLE", "critical", f"허용되지 않은 테이블: {t}")
    outs = output_columns(tree)
    if "*" in outs:
        g.add("G3_STAR", "high", "SELECT * 금지 — 필요한 컬럼만 꺼낸다")
    for c in sorted(c for c in outs if c in pii_columns and c not in allowed_pii):
        g.add("G3_PII", "critical", f"결과에 개인정보 컬럼 포함: {c}")
    if mode == "target":
        norm = " ".join(sql.lower().split())
        for p in required_predicates:
            if " ".join(p.lower().split()) not in norm:
                g.add("G4_REQUIRED", "critical", f"필수 조건 누락: {p}")
    return g


def output_columns(tree: exp.Expression) -> set[str]:
    """최종 결과로 나가는 컬럼 이름 (집계 함수 안에서만 쓰인 컬럼은 제외)."""
    selects = [tree] if isinstance(tree, exp.Select) else [s for s in tree.find_all(exp.Select)
                                                          if s.parent is tree or s.parent is None]
    cols: set[str] = set()
    for s in selects:
        for e in s.expressions:
            if isinstance(e, exp.Star) or (isinstance(e, exp.Column) and isinstance(e.this, exp.Star)):
                cols.add("*")
                continue
            for c in e.find_all(exp.Column):
                if c.find_ancestor(exp.AggFunc) is None:
                    cols.add(c.name.lower())
    return cols
