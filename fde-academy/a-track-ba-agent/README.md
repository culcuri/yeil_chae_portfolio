# BA 업무 자동화 에이전트 (FDE Academy A트랙 실습 평가, 2026-11-21)

**Language:** [English](README.en.md) · 한국어

## English summary

BA automation agent (FDE Academy A-track practical assessment, 2026-11-21). When a marketer files a Jira ticket, the agent either asks a clarifying question or drafts the recipient list and analysis with an Excel file and validation results, and it attaches them to Jira only after a BA approves. Designed and built in one day from the client scenario given in the course (Nuri Electronics online marketing team).

- Of the fixed 11 steps, the LLM handles only one: turning the request text into a conditional SQL query.
- Rules such as marketing consent, send limits and members-only sending are enforced by code wrapped around the SQL (`ba/rules.py`, `ba/guards.py`).
- Results are recounted with an independent query, attachments go out only after human approval, and bulk sends need two approvers.
- Only the schema and the ticket text go to the external model; result rows never leave the PC (`ba/egress.py`).
- An evaluation harness turns safeguards off one at a time to check that each one works (two layers off: 6 incidents; on: 0).
- Evaluation (2026-11-21 run): development gold set 20/20 with 0 critical incidents; 33 paraphrased questions 31/33 with 0 incidents; 13.3 seconds, one LLM call and $0.026 per ticket. The KPI design is in [docs/kpi.md](docs/kpi.md) (Korean).
- Client data, gold-set answers, run logs and rule configs are not included, so this repository is for reading the structure, not for running it end to end. The public demos run on synthetic data: [web app](https://nuri-ba-agent-demo.vercel.app/) · [31-step interactive demo](https://nuri-ba-agent-demo-walkthrough.vercel.app/).

---

마케터가 지라 티켓을 올리면 에이전트가 되묻기 또는 대상자·분석 초안과 엑셀, 검증 결과를 만들고, BA가 승인한 뒤에만 지라에 첨부합니다. 과제에서 받은 고객사 시나리오(누리전자 온라인마케팅실)를 바탕으로 하루 만에 설계하고 구현했습니다.

## 설계의 핵심

- 고정된 11단계 가운데 LLM은 "업무 문장을 조건 SQL로 바꾸는" 한 단계만 맡습니다.
- 수신 동의, 발송 제한, 회원만 대상 같은 규정은 코드가 SQL을 감싸 강제합니다(`ba/rules.py`, `ba/guards.py`).
- 결과는 다른 쿼리로 다시 세어 대조하고(독립 재조회), 첨부는 사람 승인 뒤에만 합니다. 대량 발송은 두 명이 승인합니다.
- 외부 모델에는 스키마와 티켓 문장만 보내고, 조회 결과 행은 PC 밖으로 나가지 않습니다(`ba/egress.py`).
- 안전장치를 하나씩 꺼서 실제로 일하는지 보는 평가 장치를 두었습니다(두 겹을 끄면 사고 6건, 켜면 0건).

## 평가 결과 (2026-11-21 평가 실행 기록)

- 개발 골드셋 20문제 20/20, 사고(Critical) 0건.
- 말을 바꾼 질문 33개에서 31/33, 사고 0건.
- 티켓 한 건 13.3초, LLM 호출 1회, $0.026.
- KPI 설계(무수정 승인율 97%와 사고 0건 게이트, 신뢰구간으로 본 시험지 크기)는 [docs/kpi.md](docs/kpi.md)에 있습니다.

## 폴더

| 경로 | 내용 |
|---|---|
| `ba/pipeline.py` | 11단계 파이프라인 |
| `ba/guards.py`, `ba/rules.py`, `ba/egress.py` | SQL 가드, 규정 감싸기, 외부 반출 경계 |
| `ba/gateway.py`, `ba/jev.py`, `ba/semantic.py` | LLM 게이트웨이, 판단 모델 포트, 프롬프트 |
| `ba/evaluate.py`, `ba/trace.py` | 평가 장치와 실행 기록 |
| `ba/console.html`, `ba/web.py` | BA 승인 콘솔 |

## 포함하지 않은 것

고객이 제공한 마스킹 추출 데이터와 스키마 파일, 골드셋 정답값, 실행 기록, 규정 설정 파일, 고객 답변을 옮긴 아키텍처 문서, 발표 자료는 외부 반출 금지 자료이거나 고객 정보를 담고 있어 올리지 않았습니다. 코드 안의 SQL 문자열에는 과제 DB의 테이블 이름이 남아 있습니다. 그래서 이 저장소만으로는 끝까지 실행되지 않고, 구조와 판단 분담을 읽는 용도입니다. 동작은 합성 데이터로 만든 공개 데모에서 직접 눌러 볼 수 있습니다.

- 웹앱: https://nuri-ba-agent-demo.vercel.app/
- 인터랙티브 데모(31단계): https://nuri-ba-agent-demo-walkthrough.vercel.app/

## 공개용 발표와 데모

[컨설팅 발표 장표 4장](slides)과 [31단계 데모 소스](walkthrough)를 함께 실었습니다. 데모는 폴더를 내려받아 로컬에서 index.html을 열면 볼 수 있습니다.
