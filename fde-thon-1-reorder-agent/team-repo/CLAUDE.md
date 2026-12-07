# FDE톤 #1 · STRATA 작업 안내 (모든 에이전트 공통)

## 먼저 읽을 것
- `docs/company-briefing-video.md` : 회사 브리핑 영상 요약 (문제·KPI·발표의 기준)
- `docs/private/problem-kpi.md` : 병목 진단과 KPI 추천 (로컬 전용, git 제외)
- `participant-kit/README.md`, `api-guide.md`, `agent-spec.md`

## 규칙
- 서버 주소와 팀 코드는 `.env`에서만 읽는다. 팀 코드를 코드·로그·명령줄에 쓰지 않는다.
- `.env`, `.mcp.json`, 회사 자료(csv/xlsx/추출 json/부서 자료)는 git에 올리지 않는다.
- 다른 에이전트도 같은 폴더에서 일한다. 같은 파일을 동시에 고치지 않는다.
- 검증(past)은 시즌마다 20회. 같은 시즌을 동시에 돌리지 않는다.
- 메신저 질문(팀당 50개)은 함부로 쓰지 않는다.
