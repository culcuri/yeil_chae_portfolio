# 회의를 기다리지 않는 리오더

**Language:** [English](README.en.md) · 한국어

## English summary

**Reorders that don't wait for meetings.** Project write-up from the FDEthon #1 final (December 5, 2026). In an operating simulation of STRATA, a fictional fashion company, for its 26FW season, team FEZE (three people) changed reorder decisions so they no longer wait for meetings and sign-offs, and left behind an operations agent.

- **Problem:** each department looked at different numbers, so reorder decisions and approvals ran late. Customers could not buy the items that were selling, and the company was left discounting stock that arrived late.
- **Root cause:** the 13 reorders of the 25FW season took 13.6 days on average from request to approval, twice the 7-day policy default. The factory shipped 9 of the 12 shipped orders on the due date. The time was lost inside the company, not at the factory.
- **Result** (final figures, 2026-12-05 16:15): operating profit rose from KRW 289M with no changes to KRW 975M, an increase of KRW 686M.
- **Not achieved:** the result fell KRW 425M short of the KRW 1.4B goal, and the stockout-day and leftover-inventory sub-goals were also missed.
- **Code:** [team-repo](team-repo) holds the full team repository (code, analysis scripts and the organizer's kit). The agent decision code is `team-repo/participant-kit/starter/feze.mjs`, and the thresholds are in `team-repo/docs/runbook.json`.
- **Role:** this is a three-person team result, not a solo achievement. Yeil Chae wrote the documents in this folder, owned the final presentation (problem definition, KPI structure and deck) and co-wrote the operations agent code with teammates. Commits in the team repository were pushed from a teammate's account.
- STRATA is a fictional company built for the event, and all figures are simulation values. The detailed documents in `docs/` are written in Korean.

Final deck: https://feze-strata-deck.vercel.app/

---

FDEthon #1 결선(2026-12-05) 프로젝트 정리. 가상 패션 회사 STRATA의 26FW 시즌 운영 시뮬레이션에서, 팀 FEZE(3인)가 리오더 결정이 회의와 결재를 기다리지 않도록 바꾸고 운영 에이전트를 남겼습니다.

## 한눈에 보기

- 문제: 부서마다 다른 숫자를 보느라 리오더 결정과 결재가 늦어, 손님은 잘 팔리는 옷을 못 사고 회사는 늦게 온 옷을 세일로 떠안았습니다.
- 원인: 25FW 리오더 13건은 품의에서 결재까지 평균 13.6일이 걸렸습니다(정책 기본값 7일의 두 배). 공장은 12건 중 9건을 납기 당일에 출고했습니다. 시간은 공장이 아니라 회사 안에서 샜습니다.
- 결과(2026-12-05 16:15 마지막 확정): 영업이익이 변경 없을 때 2.89억에서 9.75억으로, 6.86억 늘었습니다.
- 못 한 것: 목표 14억에는 4.25억 못 미쳤고, 품절 일수와 남는 재고 보조 목표도 채우지 못했습니다.

## 문서

| 문서 | 내용 |
|---|---|
| [docs/problem-and-decisions.md](docs/problem-and-decisions.md) | 문제 정의, 원인, 바꾼 결정, 속보 대응, 결과와 한계 |
| [docs/agent-design.md](docs/agent-design.md) | 운영 에이전트의 4층 설계 |
| [docs/operating-rules.md](docs/operating-rules.md) | 인계 뒤에도 남는 운영 수칙과 기준값 |
| [docs/reproduce.md](docs/reproduce.md) | 데모 재현 방법과 판단이 나오는 코드 위치 |
| [team-repo](team-repo) | 팀 저장소 전체(코드, 분석 스크립트, 주최 측 제공 키트) |

결선 발표 덱: https://feze-strata-deck.vercel.app/

## 역할과 출처

- 3인 팀 결과이며 한 사람의 단독 성과가 아닙니다.
- 이 폴더의 문서는 채예일이 정리했습니다. 담당은 결선 발표(문제 정의, KPI 구조, 발표 자료)이고, 운영 에이전트 코드는 팀원들과 함께 작성했습니다.
- 팀 저장소 전체(34개 파일)를 [team-repo](team-repo)에 그대로 두었습니다. 원본은 https://github.com/yunsulee2/fde-hackathon 이고, 팀원 동의를 받아 옮겼습니다. 에이전트 판단 코드는 `team-repo/participant-kit/starter/feze.mjs`, 기준값은 `team-repo/docs/runbook.json`입니다. 코드는 채예일과 팀원들이 함께 작성했고, 커밋은 팀원 계정으로 올라가 있습니다. 라이선스 파일은 없습니다.
- STRATA는 행사용 가상 회사이고, 수치는 시뮬레이션 값입니다.

## 결선 발표 자료

[발표 덱 PDF](final-presentation/FEZE_발표자료.pdf) · [장별 대본](final-presentation/발표대본) · [HTML 원본과 빌드 코드](final-presentation/source) · [최종 제출문](final-presentation/제출문.md)
