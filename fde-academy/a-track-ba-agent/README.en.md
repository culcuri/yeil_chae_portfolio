# BA automation agent (FDE Academy A-track practical assessment, 2026-11-21)

**Language:** English · [한국어](README.md)

When a marketer files a Jira ticket, the agent either asks a clarifying question or drafts the recipient list and analysis with an Excel file and validation results, and it attaches them to Jira only after a BA approves. I designed and built it in one day from the client scenario given in the course (Nuri Electronics online marketing team).

## Design

- Of the fixed 11 steps, the LLM handles only one: turning the request text into a conditional SQL query.
- Rules such as marketing consent, send limits and members-only sending are enforced by code wrapped around the SQL (`ba/rules.py`, `ba/guards.py`).
- Results are recounted with an independent query, and attachments go out only after human approval. Bulk sends need two approvers.
- Only the schema and the ticket text go to the external model; result rows never leave the PC (`ba/egress.py`).
- An evaluation harness turns safeguards off one at a time to check that each one does its job (two layers off: 6 incidents; on: 0).

## Evaluation results (2026-11-21 evaluation run)

- Development gold set: 20/20, 0 critical incidents.
- 33 paraphrased questions: 31/33, 0 incidents.
- Per ticket: 13.3 seconds, one LLM call, $0.026.
- The KPI design (a 97% approval-without-edits rate and a zero-incident gate, with the test-set size chosen from confidence intervals) is in [docs/kpi.md](docs/kpi.md) (Korean).

## Folders

| Path | Contents |
|---|---|
| `ba/pipeline.py` | 11-step pipeline |
| `ba/guards.py`, `ba/rules.py`, `ba/egress.py` | SQL guard, rule wrapping, data-egress boundary |
| `ba/gateway.py`, `ba/jev.py`, `ba/semantic.py` | LLM gateway, decision-model port, prompts |
| `ba/evaluate.py`, `ba/trace.py` | Evaluation harness and run logs |
| `ba/console.html`, `ba/web.py` | BA approval console |

## Not included

The masked data extract and schema files from the client, the gold-set answers, run logs, rule configuration files, the architecture document that records the client's answers, and the presentation are not uploaded, because they may not leave the course or they contain client information. Table names from the course database remain in the SQL strings in the code. So this repository does not run end to end on its own; it is for reading the structure and how decisions are split. You can try the behavior in the public demos built on synthetic data.

- Web app: https://nuri-ba-agent-demo.vercel.app/
- Interactive demo (31 steps): https://nuri-ba-agent-demo-walkthrough.vercel.app/

## Public slides and demo

The [4 consulting slides](slides) and the [31-step demo source](walkthrough) are included. To view the demo, download the folder and open `index.html` locally.
