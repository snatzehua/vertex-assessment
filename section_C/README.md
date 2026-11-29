# Section C: Review an AI-written fix

## Submission files (read these)
| File | What it is |
|---|---|
| [`review.md`](review.md) | **Start here.** Problems ranked by severity, merge decision, open questions (≤200 words), with the added tests inline |
| [`test_review.py`](test_review.py) | The added pytest tests. 5 are `xfail(strict=True)`: they expose bugs in the PR and are expected to fail until it is fixed |
| [`ai_log.md`](ai_log.md) | AI log (≤80 words), then the decision record: user decisions vs AI assumptions |

## Supporting material
| Folder | Contents |
|---|---|
| `pr/` | The PR under review, `fix.py` and `test_fix.py`, exactly as provided (checksums unchanged) |
| `reference/` | `reference_fix.py`: the reviewer's suggested fix, used only to prove the added tests are correct |
| `conftest.py` | Puts `pr/` and `reference/` on the import path so both test files run from here |

## Run
```bash
cd section_C
../.venv/bin/python -m pytest -q                                                  # PR as submitted: 8 passed, 5 xfailed
FIX_MODULE=reference_fix ../.venv/bin/python -m pytest -q --runxfail test_review.py   # reference fix: 9 passed
```
