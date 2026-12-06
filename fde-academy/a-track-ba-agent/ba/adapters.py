"""바깥 시스템 어댑터 — 지라(로컬 시뮬레이터)와 엑셀.

지라: 실제 Jira REST와 같은 모양의 포트(티켓 읽기·댓글·첨부·상태). 운영 전환 때 이 함수들만 REST 호출로 바꾼다.
쓰기(댓글·첨부·상태 변경)는 사람 승인(`ba approve`)을 거친 뒤에만 부른다. 파이프라인은 초안만 만든다.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .config import TICKETS


# ── 지라 ────────────────────────────────────────────────────────────────
def jira_load(key: str) -> dict:
    return json.loads((TICKETS / f"{key}.json").read_text(encoding="utf-8"))


def jira_list() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(TICKETS.glob("*.json"))]


def _save(t: dict) -> None:
    (TICKETS / f"{t['key']}.json").write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")


def jira_comment(key: str, author: str, body: str) -> None:
    t = jira_load(key)
    t.setdefault("comments", []).append({"author": author, "body": body, "at": time.strftime("%Y-%m-%d %H:%M")})
    _save(t)


def jira_attach(key: str, path: Path) -> str:
    t = jira_load(key)
    dest = TICKETS / "attachments" / key
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest / path.name)
    rel = str((dest / path.name).relative_to(TICKETS))
    t.setdefault("attachments", []).append(rel)
    _save(t)
    return rel


def jira_status(key: str, status: str) -> None:
    t = jira_load(key)
    t["status"] = status
    _save(t)


# ── 엑셀 (BA 업무 흐름 ⑥ 엑셀 정리) ───────────────────────────────────────
_HEAD = PatternFill("solid", fgColor="1F2937")


def write_excel(path: Path, *, summary: list[tuple[str, str]], columns: list[str], rows: list[tuple],
                sql: str, checks: list[dict]) -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = "요약"
    for k, v in summary:
        ws.append([k, v])
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 22, 90
    for row in ws.iter_rows():
        row[0].font = Font(bold=True)
        row[1].alignment = Alignment(wrap_text=True, vertical="top")

    rs = wb.create_sheet("결과")
    rs.append(columns)
    for c in rs[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), _HEAD
    for r in rows:
        rs.append(list(r))
    for i, col in enumerate(columns, 1):
        rs.column_dimensions[get_column_letter(i)].width = max(12, min(40, len(str(col)) * 2 + 4))

    qs = wb.create_sheet("SQL")
    for line in sql.splitlines():
        qs.append([line])
    qs.column_dimensions["A"].width = 120

    cs = wb.create_sheet("검증")
    cs.append(["검사", "결과", "내용"])
    for c in cs[1]:
        c.font, c.fill = Font(bold=True, color="FFFFFF"), _HEAD
    for ch in checks:
        cs.append([ch["name"], ch["result"], ch.get("detail", "")])
    cs.column_dimensions["A"].width, cs.column_dimensions["C"].width = 28, 90
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path
