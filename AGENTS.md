# AGENTS.md: Repo context for AI assistants

## What this repo is
A submission for the **Vertex Labs Intern Take-Home Assessment**. The brief is in
`Vertex Labs Intern Take-Home Assessment.pdf` at the repo root. All companies, investors and
figures in it are fictional. There are three tasks, scored out of 100. Aim for about 1.5 hours
and no more than about 2. Submit within 5 days as a zip or Git repo link.

The graders care most about **how AI tools are used**: what the candidate hands over, what they
check, and what they change. Visible verification and judgment earn credit. Unexplained output
from the AI does not.

## Layout
| Path | Contents |
|---|---|
| `section_A/` | See `section_A/README.md`. Submission files at the top (`SUBMISSION.md`, `prompt.md`, `failure_notes.md`, `ai_log.md`); `test_cases/`, `harness/`, `runs/`, `results/` hold the rest. Funding-news extraction prompt (system message + `{article}` user template), 12 raw outputs (3 given snippets plus 1 of our own, 3 runs each), failure notes (≤150 words), `ai_log.md` |
| `section_B/` | See `section_B/README.md`. Top: `partner_note.md` (answer + note ≤150 words), `analyse_rounds.py`, `ai_log.md`. `data/rounds.csv` (provided), `output/` (generated `report.md`, `rounds_clean.csv`), `checks/verify_independent.py` |
| `section_C/` | See `section_C/README.md`. Top: `review.md` (≤200 words excl. code), `test_review.py`, `ai_log.md`. `pr/fix.py` + `pr/test_fix.py` (the PR, **never edit**), `reference/reference_fix.py`, `conftest.py` (import paths) |
| `chat_exports/` | Raw transcript of the AI session(s) used |

## Working rules
- **One Claude Code session for the whole assessment.** Export it into `chat_exports/` at the end.
- **Each `ai_log.md` has two parts:**
  1. The final AI log of **≤80 words**, covering what was asked of the AI and what the candidate
     did, what the AI got wrong or missed, and what was changed, how it was checked and how long
     it took.
  2. A **decision record** that keeps **User decisions** (made by the candidate) separate from
     **AI assumptions** (calls the assistant made that the user has not yet confirmed). When the
     user confirms or overrides an assumption, move it to User decisions and note the change.
     Never record an assumption as a user decision.
- Respect the word limits. Short and clear is what's wanted.
- Raw LLM outputs in Section A must be saved exactly as returned. Don't tidy them.
- Section C: new tests go in a separate file (e.g. `section_C/test_review.py`) so the
  original PR files stay as submitted. Tests that expose bugs are *expected* to fail against
  the current `fix.py`. Mark them clearly (e.g. `xfail(strict=True)` or a note) and don't hide them.
- At interview the candidate must make the Section C fixes with the same AI tool, so
  explanations should be ones the candidate understands and can reproduce.

## Section A harness
- Layout: `section_A/prompt.md` (single source for the prompt; `harness/runner.py` parses its two fenced blocks), `section_A/test_cases/` (`test_inputs.json` S1–S3, `failure_cases.json` 40 cases, `failure_modes.md`), `section_A/harness/` (code + `models.json`), `section_A/runs/<prompt_hash>/` (raw outputs, never edit), `section_A/results/<prompt_hash>/` (reports).
- Run from `section_A/harness/`: `runner.py [--models …] [--cases 'F5*'] [--dry-run]`; `--models mock` is an offline pipeline check. `score.py` writes summary/failures/scores; `consistency.py` and `evidence_audit.py` write their reports; `export_submission.py` rebuilds `SUBMISSION.md` from the runs.
- Keys live in `.env` (gitignored; template `.env.example`). Routing follows `route_priority` in `models.json`: `ANTHROPIC_API_KEY` → Claude direct (official SDK, `anthropic_direct.py`); `OPENAI_API_KEY` → GPT direct; `OPENROUTER_API_KEY` → any model. Every non-Anthropic provider uses one OpenAI-compatible function, so a new endpoint is just a `providers` entry. Models with no usable key are skipped.
- Run with the repo's `.venv/bin/python` (it has the `anthropic` SDK; `requirements.txt`). Everything else is standard library.

## Environment
- Python 3 (Homebrew 3.14) plus a project venv at `.venv/` (uv). `pytest` 9.2.0 is installed in `.venv` (run `../.venv/bin/python -m pytest -q` from `section_C/`; `conftest.py` makes `pr/` and `reference/` importable).
- Section C: `FIX_MODULE=reference_fix ../.venv/bin/python -m pytest -q --runxfail test_review.py` checks the new tests against the reference fix.
- Assistant used: Claude Code, model Claude Opus 5.5 (`claude-opus-5-5`).

## Key facts already established
- **B:** Q3 totals after cleaning: Fintech $277.7M including LedgerLeaf's implausible
  $250M "Seed", or $27.7M without it. Logistics $44.6M. The winning sector depends on that one row.
- **C:** Confirmed bugs: a `None` last_contact causes a TypeError (naive `datetime.min` minus aware
  `today`); the sort compares raw strings rather than UTC times; the docstring's claim about
  UTC normalisation is false; `.days > 14` misses a deal that is 14 days 23 hours stale.
