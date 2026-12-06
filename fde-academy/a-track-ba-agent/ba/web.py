"""BA 콘솔 — 마케터·BA가 직접 눌러 보며 의견을 주는 작동 화면 (설계 문서보다 직관적인 소통용 아웃풋).

실제 파이프라인을 돌린다: 티켓 등록 → 에이전트 처리(되묻기 / 대상자 초안) → 엑셀 → BA 승인 → 지라 반영.
    uv run ba-web   →  http://127.0.0.1:8765   (이 컴퓨터에서만 열린다)
"""
from __future__ import annotations

import json
import os
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

from . import pipeline, rules
from .adapters import jira_list, jira_load
from .cli import approve
from .config import KILL_SWITCH, PUBLIC, RUNS, TICKETS

HTML = Path(__file__).with_name("console.html")
RUN_ID = re.compile(r"[\w\-]+")


def _latest_run(key: str) -> str | None:
    runs = [d for d in RUNS.glob(f"{key}-*") if (d / "result.json").exists()]
    return max(runs, key=lambda d: d.stat().st_mtime).name if runs else None


def _payload(run_id: str) -> dict:
    d = RUNS / run_id
    res = json.loads((d / "result.json").read_text(encoding="utf-8"))
    trace = [json.loads(x) for x in (d / "trace.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return {"result": res, "summary": json.loads((d / "summary.json").read_text(encoding="utf-8")), "trace": trace,
            "draft": (d / "jira_draft.md").read_text(encoding="utf-8"),
            "approved": json.loads((d / "approved.json").read_text()) if (d / "approved.json").exists() else None,
            "excel": Path(res["excel"]).name if res.get("excel") else None}


def _evals() -> list[dict]:
    keys = ("tag", "knobs", "passed", "total", "slices", "critical", "avg_cost_usd", "p95_sec", "llm_calls")
    reps = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(RUNS.glob("eval-*/report.json"))]
    return [{k: r.get(k) for k in keys} for r in reps]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args) -> None:
        pass

    def _send(self, body: bytes, ctype: str, code: int = 200, extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(json.dumps(obj, ensure_ascii=False, default=str).encode(), "application/json; charset=utf-8", code)

    def _run_ok(self, rid: str) -> bool:
        return bool(RUN_ID.fullmatch(rid)) and (RUNS / rid / "result.json").exists()

    def do_GET(self) -> None:  # noqa: N802
        p = urlparse(self.path).path
        if p == "/":
            return self._send(HTML.read_bytes(), "text/html; charset=utf-8")
        if p == "/api/tickets":
            items = []
            for t in jira_list():
                rid = _latest_run(t["key"])
                res = json.loads((RUNS / rid / "result.json").read_text(encoding="utf-8")) if rid else None
                items.append({**t, "run_id": rid, "agent_status": res["status"] if res else None})
            return self._json({"tickets": items, "kill": KILL_SWITCH.exists()})
        if p.startswith("/api/run/"):
            rid = unquote(p.rsplit("/", 1)[1])
            return self._json(_payload(rid)) if self._run_ok(rid) else self._json({"error": "없는 실행"}, 404)
        if p == "/api/evals":
            return self._json({"evals": _evals()})
        if p == "/api/rules":
            return self._json({"locked": rules.locked(), "terms": rules.terms(), "history": rules.history()})
        if p.startswith("/api/rules/job/"):
            jid = unquote(p.rsplit("/", 1)[1])
            return self._json(rules.JOBS.get(jid) or {"error": "없는 검증"}, 200 if jid in rules.JOBS else 404)
        if p.startswith("/files/"):
            parts = [unquote(x) for x in p.split("/")[2:]]
            if len(parts) == 2 and self._run_ok(parts[0]) and parts[1].endswith(".xlsx"):
                f = (RUNS / parts[0] / parts[1]).resolve()
                if f.is_file() and (RUNS / parts[0]).resolve() == f.parent:
                    return self._send(f.read_bytes(),
                                      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                      extra={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(parts[1])}"})
            return self._json({"error": "파일 없음"}, 404)
        return self._json({"error": "없는 경로"}, 404)

    def do_POST(self) -> None:  # noqa: N802
        p = urlparse(self.path).path
        if self.client_address[0] not in ("127.0.0.1", "::1") and not os.environ.get("BA_WEB_REMOTE_WRITE"):
            return self._json({"error": "발표용 공유 화면은 보기 전용입니다 — 처리·승인은 발표자 PC에서만"}, 403)
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "JSON 형식 오류"}, 400)
        if p == "/api/run":
            key = str(body.get("key", ""))
            if not re.fullmatch(r"[A-Z]+-\d+", key) or not (TICKETS / f"{key}.json").exists():
                return self._json({"error": "없는 티켓"}, 404)
            r = pipeline.run(jira_load(key))
            return self._json(_payload(r.run_id))
        if p == "/api/ticket":
            title, text = str(body.get("title", "")).strip()[:200], str(body.get("body", "")).strip()[:2000]
            if not title or not text:
                return self._json({"error": "제목과 본문을 적어 주세요"}, 400)
            nums = [int(x.stem.split("-")[1]) for x in TICKETS.glob("MKT-*.json")]
            key = f"MKT-{max(nums + [200]) + 1}"
            t = {"key": key, "title": title, "body": text, "reporter": str(body.get("reporter") or "마케터")[:40],
                 "created": time.strftime("%Y-%m-%d"), "status": "OPEN", "comments": [], "attachments": []}
            (TICKETS / f"{key}.json").write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")
            return self._json({"key": key})
        if p == "/api/approve":
            rid = str(body.get("run_id", ""))
            if not self._run_ok(rid):
                return self._json({"error": "없는 실행"}, 404)
            code, msg = approve(rid, [str(x)[:30] for x in body.get("by", [])])
            return self._json({"ok": code == 0, "message": msg, **_payload(rid)})
        if PUBLIC and p in ("/api/rules/check", "/api/rules/apply", "/api/kill"):
            return self._json({"error": "공개 데모에서는 규칙 변경·긴급정지를 잠갔습니다 — 발표자 PC에서 시연"}, 403)
        if p == "/api/rules/check":
            new = str(body.get("terms", ""))
            if not new.strip() or len(new) > 20_000:
                return self._json({"error": "용어 정의가 비었거나 너무 깁니다"}, 400)
            return self._json({"job": rules.start_check(new, str(body.get("by", ""))[:30])})
        if p == "/api/rules/apply":
            ok, msg = rules.apply(str(body.get("job", "")), str(body.get("by", ""))[:30])
            return self._json({"ok": ok, "message": msg, "history": rules.history()})
        if p == "/api/kill":
            if body.get("on"):
                KILL_SWITCH.touch()
            else:
                KILL_SWITCH.unlink(missing_ok=True)
            return self._json({"kill": KILL_SWITCH.exists()})
        return self._json({"error": "없는 경로"}, 404)


def main() -> None:
    port = int(os.environ.get("BA_WEB_PORT", "8765"))
    srv = ThreadingHTTPServer((os.environ.get("BA_WEB_HOST", "127.0.0.1"), port), Handler)
    print(f"BA 콘솔: http://127.0.0.1:{port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
