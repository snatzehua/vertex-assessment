# Vertex Labs Intern Take-Home Assessment: submission

All companies, investors and figures are fictional (from the brief: `Vertex Labs Intern Take-Home Assessment.pdf`).
Every section was done in one Claude Code session (Claude Opus 5.5); the raw transcript is in `chat_exports/`.

## Where to look
| Section | Start here | Also submitted |
|---|---|---|
| **A. Prompt and evaluate** | [`section_A/SUBMISSION.md`](section_A/SUBMISSION.md): model, prompt, my test input, the 12 raw outputs, failure notes | [`prompt.md`](section_A/prompt.md), [`failure_notes.md`](section_A/failure_notes.md), [`ai_log.md`](section_A/ai_log.md) |
| **B. Messy data question** | [`section_B/partner_note.md`](section_B/partner_note.md): slide answer + note to the partner | [`analyse_rounds.py`](section_B/analyse_rounds.py) (the code), [`ai_log.md`](section_B/ai_log.md) |
| **C. Review an AI-written fix** | [`section_C/review.md`](section_C/review.md): ranked problems, merge decision, open questions, tests | [`test_review.py`](section_C/test_review.py), [`ai_log.md`](section_C/ai_log.md) |

**Answers in one line each**
- **A:** prompt tested with Claude Opus 5.5 (12/12 required outputs correct), plus 7 other Claude/GPT models on 43 inputs as a robustness check.
- **B:** **Fintech, $277.7M** in Q3 2026. $250M of it is one unverified "Seed" round; without it, Logistics leads with $44.6M.
- **C:** **Merge with changes (blocking).** A `None` contact crashes the function, sorting ignores time zones, and the 14-day check rounds down.

Each section has its own `README.md` listing the supporting files (test cases, harness, raw runs, reports, checks).
Each `ai_log.md` opens with the ≤80-word AI log, followed by a decision record that keeps **my decisions** separate
from **the AI's assumptions**.

## Reproduce
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # or: uv venv && uv pip install -r requirements.txt
cd section_B && python3 analyse_rounds.py && python3 checks/verify_independent.py          # prints MATCH
cd ../section_C && ../.venv/bin/python -m pytest -q                                          # 8 passed, 5 xfailed
cd ../section_A/harness && ../../.venv/bin/python runner.py --dry-run --cases S1_kirana_fleet   # shows the prompt sent; real runs need keys in .env
```
API keys go in `.env` (template: `.env.example`; never committed).
