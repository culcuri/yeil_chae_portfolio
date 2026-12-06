"""경로 · 판단 임계값(τ) · 예산 · 대상 규모 게이트 · 단계별 모델.

확률을 행동으로 바꾸는 기준(τ)과 예산은 프롬프트가 아니라 여기(코드)에 둔다 (5주차).
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SEMANTIC = ROOT / "semantic"
TICKETS = Path(os.environ.get("BA_TICKETS", ROOT / "tickets"))
RUNS = Path(os.environ.get("BA_RUNS", ROOT / "runs"))
DB_PATH = Path(os.environ.get("BA_DB", DATA / "dwh.duckdb"))
CACHE = Path(os.environ.get("BA_CACHE", DATA))  # 결과 캐시 쓰기 위치 (서버리스는 /tmp)
PUBLIC = bool(os.environ.get("BA_PUBLIC"))  # 공개 데모: 합성 데이터·녹화 재생·규칙 변경 잠금
KILL_SWITCH = DATA / "KILL"  # 이 파일이 있으면 모든 실행을 즉시 BA에게 이관한다 (킬스위치)


def _load_env(path: Path = ROOT / ".env") -> None:
    """KEY=VALUE만 읽는다. 값은 어디에도 출력하지 않는다 (키는 사람이 넣고, 에이전트는 이름만 안다)."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = (s.strip() for s in line.split("=", 1))
            if v and not os.environ.get(k):
                os.environ[k] = v.strip("'\"")


_load_env()

TODAY = os.environ.get("BA_TODAY", "")  # 평가 재현용 기준일 고정 (Golden 환경 고정, 5주차)

TAU = {
    "req_type": 0.60,  # 요청 유형 Choice 확신도가 이 미만이면 BA 확인(사람)
    "stated": 0.50,    # Noul "요청에 명시돼 있나" 확률이 이 미만이면 되묻기
}
AUDIENCE = {
    "review": 50_000,       # 이 이상이면 BA 2인 승인
    "hard_cap": 1_000_000,  # 이 이상이면 실행 차단 (조건 누락 의심 — "500만 명 오발송" 방지)
}
BUDGET = {"llm_calls": 4, "sql_attempts": 2, "analysis_rows": 1000, "min_group": 10}

# 단계별 모델은 설정값이다. POC는 좋은 모델로 빨리, 운영 전환 때 골드셋으로 한 단계씩 내려 본다 (6주차)
MODELS = {
    "spec": os.environ.get("BA_MODEL_SPEC", "claude-opus-5-5"),
    "sql": os.environ.get("BA_MODEL_SQL", "claude-opus-5-5"),
    "answer": os.environ.get("BA_MODEL_ANSWER", "claude-haiku-5-5"),
}
