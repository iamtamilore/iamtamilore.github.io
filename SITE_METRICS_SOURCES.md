# Public metric sources

Observation date: 2026-11-29
Scope: metrics replaced during the coordinated site refresh.

| Public metric | Value | Authoritative source | Exact query or read | Observation date |
|---|---:|---|---|---|
| Public YouTube videos across Proof Tested, Forgotten Fronts and Zenpai | 70 | Local pipeline state built from the channel posting ledgers and live channel listings | `python3 /home/newtazer/repos/zenpai-pipeline/scripts/pipeline/state.py`; `live` rows: Proof Tested 18, Forgotten Fronts 24, Zenpai 28 | 2026-11-29 |
| Whybit public YouTube videos | 3 | Local pipeline state built from the channel posting ledgers and live channel listings | Same `state.py` read; `live` row: Whybit 3 | 2026-11-29 |
| Scheduled YouTube videos across the three volume channels | 5 | Local pipeline state built from the channel posting ledgers | Same `state.py` read; `scheduled` rows: Proof Tested 2, Forgotten Fronts 3, Zenpai 0 | 2026-11-29 |
| Model-gateway calls since 9 October 2026 | 77,604 | `~/.llm/ledger.sqlite`, `calls` table | `SELECT COUNT(*) FROM calls;` at `2026-11-29T05:13:54Z`; the ledger's first row is `2026-10-09T11:02:02Z` | 2026-11-29 |
| Registered scheduled jobs | 41 | `~/.cron-ledger/registry.json` | `len(json.load(open("~/.cron-ledger/registry.json")))` | 2026-11-29 |
| Cron-ledger run records | 13,770 | `~/.cron-ledger/ledger.jsonl` | `wc -l ~/.cron-ledger/ledger.jsonl` at `2026-11-29T05:13:54Z` | 2026-11-29 |
| Monitored cron health at the observation snapshot | 13 healthy, 3 late or failing | Local pipeline state | `python3 /home/newtazer/repos/zenpai-pipeline/scripts/pipeline/state.py`; 16 monitored rows shown, 13 marked `ok`, 3 marked `LATE` | 2026-11-29 |
| Public work index | 37 systems | Agent Foundations CV work inventory used by `build_work_index.py` | Existing generated work inventory; count checked by the builder | 2026-11-29 |

The model-call total and the cron-ledger record count are separate quantities. The former counts model-gateway calls; the latter counts scheduled-job runs.

No human-rater completion metric is published. The independent evaluation remains pending.
