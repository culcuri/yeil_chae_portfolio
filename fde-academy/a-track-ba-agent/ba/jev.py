"""판단 모델 Jev(TypeSafe System One) 포트 — 글을 쓰지 않고 선택지·확률만 돌려준다.

- 파이프라인 단계(hook) 안에서만 부른다. LLM의 도구로 주지 않는다 (5주차: Jev를 LLM 툴로 부르면 두 번 일하는 것).
- τ(임계값)는 부르는 쪽 코드(config.TAU)가 정한다.
- 같은 요청은 녹화본을 재생한다(data/jev_cache) → 평가 재현성 · 비용 0. JEV_MODE=replay면 네트워크를 쓰지 않는다.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
import urllib.request

from . import egress
from .config import DATA

URL = os.environ.get("TYPESAFE_BASE_URL", "https://api.typesafe.ai") + "/v1/systemone"
MODEL = os.environ.get("TYPESAFE_MODEL", "jev-latest")
CACHE = DATA / "jev_cache"


def _key() -> str:
    k = os.environ.get("TYPESAFE_API_KEY", "").strip()
    if not k:
        try:
            k = subprocess.run(["security", "find-generic-password", "-s", "typesafe-jev-apikey", "-w"],
                               capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception:
            k = ""
    return k


def choice(**options: str) -> dict:
    return {"type": "choice", "criteria": options}


def noul(instructions: str) -> dict:
    return {"type": "noul", "instructions": instructions}


def ask(state: str, questions: dict, *, tracer=None, stage: str = "jev") -> dict | None:
    """{이름: choice(...)|noul(...)} → {이름: {"value": 라벨|확률, "confidence": float|None}}. 실패하면 None."""
    state, masked = egress.mask(state[:1500])
    body = {"model": MODEL, "state": state, "questions": questions}
    digest = hashlib.sha256(json.dumps(body, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
    f = CACHE / f"{digest}.json"
    t, out, source = time.time(), None, "replay"
    if f.exists():
        out = json.loads(f.read_text())
    elif os.environ.get("JEV_MODE") == "replay":
        source = "miss"
    else:
        source = "live"
        try:
            req = urllib.request.Request(URL, data=json.dumps(body, ensure_ascii=False).encode(),
                                         headers={"Authorization": f"Bearer {_key()}",
                                                  "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                out = json.load(r)
            CACHE.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(out, ensure_ascii=False))
        except Exception as e:  # 판단 모델 장애: fail-open/closed는 부른 쪽이 정한다
            source = f"error:{type(e).__name__}"
    ans = None
    if out and out.get("answers"):
        ans = {k: {"value": v.get("choice", v.get("noul", v.get("score"))), "confidence": v.get("confidence")}
               for k, v in out["answers"].items()}
    if tracer is not None:
        if source == "live":
            tracer.counters["jev_calls"] += 1
        if masked:
            egress.audit(tracer, stage, "jev", state, masked)
        u = (out or {}).get("usage", {})
        tracer.log(stage, "jev", "systemone", input={"questions": sorted(questions)}, output=ans,
                   ms=round((time.time() - t) * 1000), source=source, model=(out or {}).get("model"),
                   tokens_in=u.get("input_tokens"), tokens_out=u.get("output_tokens"))
    return ans
