# FDE톤 #1 · STRATA · 팀 FEZE

주제: "당신이 FDE라면 우리 회사를 어떻게 AX하겠습니까?"

## 구조
- `docs/company-briefing-video.md` : 회사 브리핑 영상 요약 (먼저 읽기)
- `analysis/` : 병목 분석 스크립트 (회사 데이터는 `company-data/`에 두고 git에 올리지 않음)
- `participant-kit/` : 대회 참가자 키트 (운영 에이전트 `starter/agent.mjs`)

## 규칙
- `.env`(STRATA_URL, STRATA_CODE)는 올리지 않는다. 팀 코드를 코드·로그·명령줄에 쓰지 않는다.
- 회사 자료(csv/xlsx/json 추출본, 부서 자료, 분석 결과 수치)는 올리지 않는다. `company-data/`, `docs/private/`는 gitignore.

## 분석 실행
```bash
DATA_DIR=./company-data node analysis/01_overview.mjs
DATA_DIR=./company-data node analysis/02_size_cover_reorder.mjs
```
