"""실행 기록(트레이스) — 단계(stage_id)마다 누가(code·jev·llm·human) 무엇을 판단했는지 한 줄씩 남긴다.

6주차: 운영에선 터미널 로그를 아무도 안 본다 → 기록을 쌓고 태그로 문제 사례만 골라 본다.
직접 만든 에이전트는 끝에 몰아 보내지 않고 단계마다 바로 쓴다(실시간).
"""
from __future__ import annotations

import json
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

from .config import RUNS


class Tracer:
    def __init__(self, ticket: str, run_id: str | None = None, root: Path = RUNS):
        self.ticket = ticket
        self.run_id = run_id or f"{ticket}-{time.strftime('%H%M%S')}-{uuid.uuid4().hex[:4]}"
        self.dir = root / self.run_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.t0 = time.time()
        self.counters = {"llm_calls": 0, "jev_calls": 0, "tokens_in": 0, "tokens_out": 0,
                         "cache_read": 0, "cost_usd": 0.0}
        self.tags: set[str] = set()
        self.events: list[dict] = []

    def log(self, stage: str, actor: str, name: str, *, input=None, output=None, ms=None, **meta) -> dict:
        ev = {"ts": round(time.time(), 3), "run_id": self.run_id, "stage": stage, "actor": actor,
              "name": name, "ms": ms, "input": input, "output": output, "meta": meta}
        self.events.append(ev)
        with open(self.dir / "trace.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False, default=str) + "\n")
        return ev

    @contextmanager
    def span(self, stage: str, actor: str, name: str, input=None):
        t, box = time.time(), {}
        try:
            yield box
        finally:
            self.log(stage, actor, name, input=input, output=box.get("output"),
                     ms=round((time.time() - t) * 1000), **box.get("meta", {}))

    def tag(self, *tags: str) -> None:
        self.tags.update(tags)

    def summary(self, **outcome) -> dict:
        s = {"run_id": self.run_id, "ticket": self.ticket, "total_ms": round((time.time() - self.t0) * 1000),
             **self.counters, "tags": sorted(self.tags), **outcome}
        (self.dir / "summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=2, default=str))
        return s
