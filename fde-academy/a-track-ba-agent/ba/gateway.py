"""모델 게이트웨이 — 모든 LLM 호출은 이 한 곳으로 (5주차 ADR-008 패턴).

공급자: ANTHROPIC_API_KEY(공식 SDK) → claude CLI(POC 대체 경로) → mock(테스트·오프라인 평가).
캐시(4주차): system = 고정 지시 + 시맨틱 레이어(안 바뀜, cache_control). 티켓·기준일은 user 쪽 뒤에 붙인다.
경계(4·5주차): 나가기 전에 가명처리·감사. 조회 결과(고객 행)는 절대 넣지 않는다.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time

from . import egress
from .config import BUDGET, DATA, MODELS

PRICE = {  # USD / 1M 토큰: 입력, 출력, 캐시 읽기, 캐시 쓰기(5분 TTL)
    "claude-opus-5-5": (4.0, 20.0, 0.20, 5.0),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10, 2.5),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
}


class BudgetExceeded(RuntimeError):
    pass


class LLMError(RuntimeError):
    pass


def provider() -> str:
    if os.environ.get("BA_LLM"):
        return os.environ["BA_LLM"]
    return "anthropic" if os.environ.get("ANTHROPIC_API_KEY") else "claude_cli"


def _cost(model: str, tin: int, tout: int, cread: int, cwrite: int) -> float:
    p = PRICE.get(model, PRICE["claude-opus-5-5"])
    return (tin * p[0] + tout * p[1] + cread * p[2] + cwrite * p[3]) / 1e6


def complete(system: str, user: str, *, stage: str, tracer, role: str = "sql",
             max_tokens: int = 4000, effort: str = "low", mock=None) -> str:
    if tracer.counters["llm_calls"] >= BUDGET["llm_calls"]:
        tracer.tag("budget_exceeded")
        raise BudgetExceeded(f"LLM 호출 상한 {BUDGET['llm_calls']}회 초과")
    prov, model = provider(), MODELS[role]
    user, masked = egress.mask(user)
    egress.audit(tracer, stage, prov, user, masked)
    tracer.counters["llm_calls"] += 1
    t = time.time()
    # 녹화·재생: 손잡이 실험은 LLM 출력을 고정해야 '그 손잡이의 효과'만 잴 수 있다 (LLM_MODE=replay)
    rec = DATA / "llm_cache" / (hashlib.sha256(f"{model}\n{system}\n{user}".encode()).hexdigest()[:24] + ".json")
    if os.environ.get("LLM_MODE") == "replay" and rec.exists():
        text, usage, cost, prov = json.loads(rec.read_text(encoding="utf-8"))["text"], {}, 0.0, "replay"
    elif prov == "mock":
        text, usage, cost = (mock(user) if mock else ""), {}, 0.0
    elif prov == "anthropic":
        text, usage, cost = _anthropic(system, user, model, max_tokens, effort)
    else:
        text, usage, cost = _claude_cli(system, user, model)
    if prov in ("anthropic", "claude_cli"):
        rec.parent.mkdir(exist_ok=True)
        rec.write_text(json.dumps({"model": model, "text": text}, ensure_ascii=False), encoding="utf-8")
    tin, tout = usage.get("input_tokens") or 0, usage.get("output_tokens") or 0
    cread, cwrite = usage.get("cache_read_input_tokens") or 0, usage.get("cache_creation_input_tokens") or 0
    tracer.counters["tokens_in"] += tin + cread + cwrite
    tracer.counters["tokens_out"] += tout
    tracer.counters["cache_read"] += cread
    tracer.counters["cost_usd"] += cost
    tracer.log(stage, "llm", f"{prov}:{model}", input={"chars": len(user)}, output=text[:3000],
               ms=round((time.time() - t) * 1000), tokens_in=tin, tokens_out=tout,
               cache_read=cread, cache_write=cwrite, cost_usd=round(cost, 6))
    return text


def _anthropic(system: str, user: str, model: str, max_tokens: int, effort: str):
    import anthropic

    client = anthropic.Anthropic()
    kw = dict(model=model, max_tokens=max_tokens, output_config={"effort": effort},
              system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
              messages=[{"role": "user", "content": user}])
    try:
        if model in ("claude-opus-5-5", "claude-sonnet-5-5"):  # 거절 시 서버 측 대체 모델 (스킬 기본값)
            resp = client.beta.messages.create(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kw)
        else:
            resp = client.messages.create(**kw)
    except anthropic.RateLimitError as e:
        raise LLMError("요청 한도 초과(429) — 잠시 뒤 재시도") from e
    except anthropic.APIStatusError as e:
        raise LLMError(f"API 오류 {e.status_code}: {e.message}") from e
    except anthropic.APIConnectionError as e:
        raise LLMError("API 연결 실패") from e
    if resp.stop_reason == "refusal":
        raise LLMError("모델이 요청을 거절함")
    u = resp.usage
    usage = {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
             "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", 0) or 0,
             "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", 0) or 0}
    text = "".join(b.text for b in resp.content if b.type == "text")
    return text, usage, _cost(model, usage["input_tokens"], usage["output_tokens"],
                              usage["cache_read_input_tokens"], usage["cache_creation_input_tokens"])


def _claude_cli(system: str, user: str, model: str):
    """POC 대체 경로: 도구·훅·전역 설정 없이 순수 모델 호출만 한다."""
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")}
    cmd = ["claude", "-p", user, "--model", model, "--system-prompt", system, "--output-format", "json",
           "--tools", "", "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands",
           "--setting-sources", "project"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=240, env=env, cwd="/tmp")
    except FileNotFoundError as e:  # 공개 데모: LLM 연결 없음 → 녹화된 티켓만 처리
        raise LLMError("LLM 미연결 — 공개 데모는 녹화된 요청만 처리합니다") from e
    try:
        d = json.loads(r.stdout)
    except json.JSONDecodeError as e:
        raise LLMError(f"claude CLI 응답 해석 실패: {(r.stderr or r.stdout)[:200]}") from e
    if d.get("is_error"):
        raise LLMError(str(d.get("result"))[:200])
    return d.get("result", ""), d.get("usage", {}), float(d.get("total_cost_usd") or 0)


def parse_json(text: str) -> dict:
    """모델 출력에서 JSON 객체 하나를 꺼낸다 (코드펜스·앞뒤 말 허용). 실패하면 ValueError."""
    s, e = text.find("{"), text.rfind("}")
    if s < 0 or e <= s:
        raise ValueError("JSON 객체 없음")
    return json.loads(text[s:e + 1])
