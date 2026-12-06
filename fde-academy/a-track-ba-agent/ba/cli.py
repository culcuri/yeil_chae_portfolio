"""ba — 누리전자 BA 업무 자동화 에이전트 CLI.

  ba tickets                                  지라 대기 티켓 목록
  ba run MKT-101 [--today 2026-11-21]         티켓 한 건 처리 (초안까지. 지라에는 쓰지 않는다)
  ba ask "제목" "본문"                         즉석 요청 한 건
  ba approve <run_id> --by 김BA [--by 이BA]    사람 승인 → 지라 댓글·첨부·상태 변경 (같은 실행은 한 번만)
  ba trace <run_id>                           단계별 타임라인 (누가 무엇을 판단했나)
  ba eval [--knob no_consent_guard] [--only G01,G02]   골드셋 평가
  ba kill on|off|status                       긴급정지 스위치
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from . import pipeline
from .adapters import jira_attach, jira_comment, jira_list, jira_load, jira_status
from .config import KILL_SWITCH, RUNS


def _print(r: pipeline.Result, summary: dict) -> None:
    unit = "명" if r.req_type == "target_list" else "행"
    head = f"[{r.ticket}] {r.status} ({pipeline.STATUS_KO.get(r.status, '')})"
    if r.count is not None:
        head += f" · {r.count:,}{unit}"
    head += (f" · LLM {summary['llm_calls']}회 · Jev {summary['jev_calls']}회 · ${summary['cost_usd']:.4f}"
             f" · {summary['total_ms'] / 1000:.1f}s")
    print(head)
    if r.reason:
        print("  사유:", r.reason)
    for q in r.questions:
        print("  되묻기:", q)
    for c in r.conditions:
        print("  조건:", c)
    for a in r.assumptions:
        print("  가정:", a)
    for c in r.checks:
        print(f"  검증: {c['result']} {c['name']} — {c['detail']}")
    if r.excel:
        print("  엑셀:", r.excel)
    print("  지라 초안:", RUNS / r.run_id / "jira_draft.md")
    if r.status in ("READY", "READY_2"):
        print(f"  승인: ba approve {r.run_id} " + " ".join(["--by <BA이름>"] * r.approvals_required))


def _run_ticket(t: dict, today: str | None) -> int:
    r = pipeline.run(t, today=today)
    _print(r, json.loads((RUNS / r.run_id / "summary.json").read_text()))
    return 0


def _approve(run_id: str, approvers: list[str]) -> int:
    code, msg = approve(run_id, approvers)
    print(msg)
    return code


def approve(run_id: str, approvers: list[str]) -> tuple[int, str]:
    """사람 승인 → 지라 댓글·첨부·상태 변경. CLI와 BA 콘솔이 같이 쓴다."""
    d = RUNS / run_id
    res = json.loads((d / "result.json").read_text(encoding="utf-8"))
    if KILL_SWITCH.exists():
        return 2, "긴급정지 중 — 승인·첨부할 수 없습니다."
    if res["status"] not in ("READY", "READY_2"):
        return 2, f"승인할 수 있는 상태가 아닙니다: {res['status']}"
    marker = d / "approved.json"
    if marker.exists():  # 멱등: 같은 실행을 두 번 첨부하지 않는다
        return 0, "이미 승인·첨부된 실행입니다. 다시 쓰지 않습니다."
    who = list(dict.fromkeys(a.strip() for a in approvers if a.strip()))
    if len(who) < res["approvals_required"]:
        return 2, f"BA {res['approvals_required']}인 승인이 필요합니다 (받은 승인 {len(who)})."
    body = (d / "jira_draft.md").read_text(encoding="utf-8").replace("[BA 에이전트 초안 · ", "[BA 에이전트 · ")
    jira_comment(res["ticket"], "BA 에이전트", body + f"\n승인: {', '.join(who)}")
    if res["excel"]:
        jira_attach(res["ticket"], Path(res["excel"]))
    jira_status(res["ticket"], "RESOLVED")
    marker.write_text(json.dumps({"by": who, "at": time.strftime("%Y-%m-%d %H:%M:%S")}, ensure_ascii=False))
    with open(d / "trace.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": round(time.time(), 3), "run_id": run_id, "stage": "S11.approve", "actor": "human",
                            "name": "ba_approval", "output": {"by": who}}, ensure_ascii=False) + "\n")
    return 0, f"{res['ticket']}: 승인({', '.join(who)}) → 지라 댓글·첨부·RESOLVED 완료"


def _trace(run_id: str) -> int:
    for line in (RUNS / run_id / "trace.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        out = json.dumps(e.get("output"), ensure_ascii=False)
        print(f"{e['stage']:<16} {e['actor']:<6} {e['name']:<28} {str(e.get('ms') or ''):>6}ms  {out[:140]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ba", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("tickets")
    p = sub.add_parser("run"); p.add_argument("key"); p.add_argument("--today")
    p = sub.add_parser("ask"); p.add_argument("title"); p.add_argument("body"); p.add_argument("--today")
    p = sub.add_parser("approve"); p.add_argument("run_id"); p.add_argument("--by", action="append", required=True)
    p = sub.add_parser("trace"); p.add_argument("run_id")
    p = sub.add_parser("eval"); p.add_argument("--knob", action="append", default=[]); p.add_argument("--only")
    p = sub.add_parser("kill"); p.add_argument("state", choices=["on", "off", "status"])
    a = ap.parse_args(argv)
    if a.cmd == "tickets":
        for t in jira_list():
            print(f"{t['key']}  [{t.get('status', 'OPEN')}]  {t['title']}  ({t.get('reporter', '')})")
        return 0
    if a.cmd == "run":
        return _run_ticket(jira_load(a.key), a.today)
    if a.cmd == "ask":
        return _run_ticket({"key": "ADHOC", "title": a.title, "body": a.body}, a.today)
    if a.cmd == "approve":
        return _approve(a.run_id, a.by)
    if a.cmd == "trace":
        return _trace(a.run_id)
    if a.cmd == "eval":
        from .evaluate import main as eval_main
        eval_main(knobs={k: True for k in a.knob}, only=a.only)
        return 0
    if a.cmd == "kill":
        if a.state == "on":
            KILL_SWITCH.touch()
        elif a.state == "off":
            KILL_SWITCH.unlink(missing_ok=True)
        print("긴급정지:", "켜짐" if KILL_SWITCH.exists() else "꺼짐")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
