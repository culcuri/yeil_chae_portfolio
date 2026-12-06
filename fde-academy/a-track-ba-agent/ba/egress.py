"""경계 가드 — 밖(외부 LLM·Jev)으로 나가는 글은 가명처리하고 감사 기록을 남긴다 (4주차: 무엇이 나가고 무엇이 남나).

원칙: 외부 모델에는 '스키마 설명 + 티켓 문장'만 간다. 조회 결과(고객 행)는 절대 밖으로 나가지 않는다.
"""
from __future__ import annotations

import hashlib
import re

_PATTERNS = [
    (re.compile(r"01[016789][-. ]?\d{3,4}[-. ]?\d{4}"), "<전화번호>"),
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "<이메일>"),
    (re.compile(r"\b\d{6}[- ]?[1-4]\d{6}\b"), "<주민번호>"),
]


def mask(text: str) -> tuple[str, int]:
    n = 0
    for pat, rep in _PATTERNS:
        text, k = pat.subn(rep, text)
        n += k
    return text, n


def audit(tracer, stage: str, dest: str, text: str, masked: int) -> None:
    if tracer is None:
        return
    tracer.log(stage, "code", "egress.audit",
               output={"dest": dest, "chars": len(text), "masked": masked,
                       "sha256": hashlib.sha256(text.encode()).hexdigest()[:12]})
    if masked:
        tracer.tag("pii_masked")
