# yeil_chae_portfolio

채예일의 포트폴리오 전용 저장소입니다. FDE와 AX/AI 작업 가운데 코드와 설계 문서를 직접 읽어 볼 수 있는 것을 모았습니다.

| 폴더 | 내용 |
|---|---|
| [fde-thon-1-reorder-agent](fde-thon-1-reorder-agent) | FDE톤 #1 결선(2026-12-05). 가상 패션 회사의 리오더 결정을 바꾸고 운영 에이전트를 남긴 팀 프로젝트의 문제·결정·설계·운영 수칙 |
| [fde-academy/a-track-ba-agent](fde-academy/a-track-ba-agent) | FDE Academy A트랙 실습 평가. 지라 티켓을 읽고 승인형으로 대상자 초안을 만드는 BA 에이전트 코드와 설계 문서 |
| [fde-academy/b-track-delivery-pack](fde-academy/b-track-delivery-pack) | FDE Academy B트랙 최종 과제. AI 도입 검토 투자 권고안 요약 |

## 읽는 순서

1. 코드를 보려면 `fde-academy/a-track-ba-agent/ba/pipeline.py`부터 읽으세요. 11단계 가운데 LLM이 맡는 곳이 한 단계뿐이라는 점이 보입니다.
2. 문제를 어떻게 정의하고 결정으로 옮겼는지 보려면 `fde-thon-1-reorder-agent/docs/problem-and-decisions.md`를 읽으세요.

## 링크

- 포트폴리오: https://yeil-chae.vercel.app/
- 결선 발표 덱: https://feze-strata-deck.vercel.app/
- BA 에이전트 공개 데모(합성 데이터): https://nuri-ba-agent-demo.vercel.app/

## 원칙

- 고객·행사 제공 자료와 비밀 값은 올리지 않았습니다. 각 폴더의 README에 포함하지 않은 것을 적었습니다.
- 팀 프로젝트는 팀 결과임을 밝히고, 팀 코드는 원본 저장소 링크와 함께 `team-repo`에 그대로 두었습니다. 팀 코드와 서버 주소는 파일에 없고 `.env`에서만 읽습니다.
