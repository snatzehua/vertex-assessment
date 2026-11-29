# Section A: Prompt and evaluate

## Submission files (read these)
| File | What it is |
|---|---|
| [`SUBMISSION.md`](SUBMISSION.md) | **Start here.** Model used, the prompt, my test input, the 12 raw outputs (copied byte for byte from `runs/`), failure notes |
| [`prompt.md`](prompt.md) | The prompt (system message + `{article}` user template) with its version history. The harness reads it from here |
| [`failure_notes.md`](failure_notes.md) | Where it still fails, consistency, open requirements and my calls (≤150 words) |
| [`ai_log.md`](ai_log.md) | AI log (≤80 words), then the full decision record: user decisions vs AI assumptions |

**Model used:** Claude Opus 5.5 (`claude-opus-5-5`). Final prompt version: `8a0f6370`.

## Supporting material
| Folder | Contents |
|---|---|
| `test_cases/` | `test_inputs.json` (snippets 1–3), `failure_cases.json` (40 cases, one or more per failure mode; my test input is `F4.2_past_round`), `failure_modes.md` (38 failure modes, the spec decisions, and a map from each mode to its cases) |
| `results/` | Scored reports per prompt version: `summary.md` (model comparison), `failures.md`, `consistency.md`, `evidence.md`, `scores.json`; plus `compare_999a1717_vs_8a0f6370.md` (v1 vs v2) |
| `runs/` | Every raw model output, unedited: `runs/<prompt hash>/<model>/<case>/run<N>.json` |
| `harness/` | Code: `runner.py` (calls models), `score.py` (format checks G1–G6 plus content checks), `consistency.py`, `evidence_audit.py`, `export_submission.py`, `anthropic_direct.py`, `models.json` (model suite and routing) |

## Prompt versions
| Hash | Status |
|---|---|
| `999a1717` | v1, run on 5 models |
| `8a0f6370` | v2 (final), run on 8 models. The submitted outputs come from this version |

## Reproduce
```bash
# repo root: keys in .env (see .env.example); SDK in .venv (pip install -r requirements.txt)
cd section_A/harness
../../.venv/bin/python runner.py --models anthropic/claude-opus-5.5   # outputs saved under runs/<hash>/
../../.venv/bin/python score.py                                      # writes results/<hash>/
../../.venv/bin/python runner.py --models mock                       # offline pipeline check, no API calls
```
