"""시맨틱 레이어 로더 — layer.json(코드가 강제하는 규정) + glossary.md(LLM이 읽는 뜻 풀이 스킬) + ddl.sql(고객 제공 DDL 원문).

시스템 프롬프트는 모드와 무관하게 한 벌만 만든다 → 요청마다 앞부분이 같아 캐시가 유지된다 (4주차).
모드·기준일·티켓처럼 바뀌는 값은 gateway 호출 때 user 메시지 뒤쪽에 붙는다.
"""
from __future__ import annotations

import json
from functools import cache
from pathlib import Path

from .config import DATA, SEMANTIC

LAYER: dict = json.loads((SEMANTIC / "layer.json").read_text(encoding="utf-8"))

_HEAD = """<role>
너는 누리전자 온라인마케팅실 BA(데이터 애널리스트)를 돕는 SQL 작성자다.
마케터가 지라에 올린 요청 티켓을 Redshift SQL 한 문장으로 바꾼다. 실행·발송은 하지 않는다.
</role>

<output_contract>
JSON 객체 하나만 출력한다. 앞뒤 설명과 코드펜스를 붙이지 않는다.
{"sql": "SQL 한 문장(세미콜론 없음)", "conditions_ko": ["사람이 읽는 조건을 한 줄에 하나"], "assumptions": ["요청자가 확인할 해석"], "ambiguities": ["요청자에게 물어야 할 질문 (없으면 빈 배열)"]}
</output_contract>

<mode name="target">
- 업무 조건에 맞는 회원번호 집합만 고른다: SELECT DISTINCT m.MBR_NO FROM LX_DNS1_M m WHERE ... (결과 컬럼은 MBR_NO 하나)
- 수신 동의·발송 제한·회원 여부 조건은 쓰지 않는다. 코드가 바깥에서 강제로 붙인다.
</mode>

<mode name="analysis">
- 집계 결과만 낸다(GROUP BY). 회원 한 명 한 명의 행을 내지 않는다. NM_MSK·TEL_MSK는 쓰지 않는다.
- 회원 수를 세는 컬럼 이름은 customer_cnt로 한다. 결과는 1000행 이하로, ORDER BY를 붙인다.
</mode>
"""

_EXAMPLE = """<example mode="target">
<기준일>2026-11-21</기준일> <티켓>최근 90일 안에 김치냉장고를 위시리스트에 담은 골드 등급 회원에게 문자로 김치냉장고 기획전 안내</티켓>
{"sql": "SELECT DISTINCT m.MBR_NO FROM LX_DNS1_M m WHERE m.GRD_CD = 'G3' AND EXISTS (SELECT 1 FROM NX_EVL4_WSH w JOIN LX_KRP1_M md ON md.MDL_CD = w.MDL_CD JOIN LX_KRP2_C k ON k.CAT_CD = md.CAT_CD WHERE w.CUST_ID = 'C' || CAST(m.MBR_NO AS VARCHAR) AND k.CAT_M = '김치냉장고' AND w.ADD_TS >= TIMESTAMP '2026-08-23 00:00:00')", "conditions_ko": ["현재 등급 = 골드(G3)", "최근 90일(2026-08-23 이후) 김치냉장고 위시리스트 담기 이력 있음"], "assumptions": ["'골드 등급'은 현재 등급(LX_DNS1_M.GRD_CD) 기준", "위시리스트에서 나중에 지웠는지는 따지지 않음 (위시 테이블에 삭제 시각이 없음)"], "ambiguities": []}
</example>
"""


@cache
def system_prompt(glossary_path: str | None = None) -> str:
    """glossary_path: 룰 편집 화면의 후보 용어 정의 (검증 중에만 쓰인다). 없으면 운영 중인 glossary.md."""
    ddl = (DATA / "ddl.sql").read_text(encoding="utf-8")
    glossary = (Path(glossary_path) if glossary_path else SEMANTIC / "glossary.md").read_text(encoding="utf-8")
    return _HEAD + "\n<schema>\n" + ddl + "</schema>\n\n" + glossary + "\n" + _EXAMPLE
