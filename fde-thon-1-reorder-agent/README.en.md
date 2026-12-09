# Reorders that don't wait for meetings

**Language:** English · [한국어](README.md)

Project write-up from the FDEthon #1 final (December 5, 2026). In an operating simulation of STRATA, a fictional fashion company, for its 26FW season, team FEZE (three people) changed reorder decisions so they no longer wait for meetings and sign-offs, and left behind an operations agent.

## At a glance

- **Problem:** each department looked at different numbers, so reorder decisions and approvals ran late. Customers could not buy the items that were selling, and the company was left discounting stock that arrived late.
- **Root cause:** the 13 reorders of the 25FW season took 13.6 days on average from request to approval, twice the 7-day policy default. The factory shipped 9 of the 12 shipped orders on the due date. The time was lost inside the company, not at the factory.
- **Result** (final figures, 2026-12-05 16:15): operating profit rose from KRW 289M with no changes to KRW 975M, an increase of KRW 686M.
- **Not achieved:** the result fell KRW 425M short of the KRW 1.4B goal, and the stockout-day and leftover-inventory sub-goals were also missed.

## Documents

The documents in `docs/` are written in Korean.

| Document | Contents |
|---|---|
| [docs/problem-and-decisions.md](docs/problem-and-decisions.md) | Problem definition, root cause, the decisions we changed, how we handled breaking-news events, results and limits |
| [docs/agent-design.md](docs/agent-design.md) | The four-layer design of the operations agent |
| [docs/operating-rules.md](docs/operating-rules.md) | Operating rules and thresholds that stay in place after handover |
| [docs/reproduce.md](docs/reproduce.md) | How to reproduce the demo, and where in the code each decision is made |
| [team-repo](team-repo) | The full team repository (code, analysis scripts and the organizer's kit) |

Final deck: https://feze-strata-deck.vercel.app/

## Role and sources

- This is a three-person team result, not a solo achievement.
- Yeil Chae wrote the documents in this folder, owned the final presentation (problem definition, KPI structure and deck) and co-wrote the operations agent code with teammates.
- The full team repository (34 files) is kept as it was in [team-repo](team-repo). The original is https://github.com/yunsulee2/fde-hackathon, and it was copied here with the teammates' consent. The agent decision code is `team-repo/participant-kit/starter/feze.mjs`, and the thresholds are in `team-repo/docs/runbook.json`. Yeil Chae and teammates wrote the code together, and the commits were pushed from a teammate's account. There is no license file.
- STRATA is a fictional company built for the event, and all figures are simulation values.

## Final presentation

The deck and script are in Korean.

[Deck PDF](final-presentation/FEZE_발표자료.pdf) · [Script by slide](final-presentation/발표대본) · [HTML source and build code](final-presentation/source) · [Final submission text](final-presentation/제출문.md)
