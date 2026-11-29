# Section C: AI log

## Final AI log (≤80 words, labels included)
1. **Asked / did:** Claude Code ran the PR, probed suspected bugs, drafted the ranked review, xfail tests and a reference fix. I directed it and had a separate AI agent review the work.
2. **Wrong:** it claimed an offset test caught dropped offsets; the review showed this held only while the rounding bug existed.
3. **Changed, checked, time:** added a boundary offset test; a mutant of the fixed code now fails it. Time: ~30 min.

Chat export: `../chat_exports/` (single Claude Code session for all sections)

---

## Decision record

### User decisions
| # | Decision | Date |
|---|---|---|
| U1 | Use a single Claude Code session for the whole assessment. | 2026-11-28 |
| U2 | Proceed with Section C after B; AI drafts the review, tests and log for review. | 2026-11-28 |
| U3 | **Merge decision: merge with changes (blocking).** Confirms A2. (Severity ranking A8 not separately confirmed; stays an AI proposal.) | 2026-11-29 |

### AI assumptions (not yet confirmed by user)
| # | Assumption | Rationale | Status |
|---|---|---|---|
| A1 | Keep `fix.py` and `test_fix.py` unchanged as the PR under review. New tests go in a separate file. | The task is to review, not fix. Fixes happen at interview. | Proposed |
| A2 | ~~Reject / request changes~~ → revised to **merge with changes (blocking)**: the fixes are ~3 lines, so rejecting the PR is too strong, but #1 must be fixed before merging. | Any open deal with `last_contact=None` crashes (a confirmed TypeError). Real data includes such deals. | Confirmed by user → U3 |
| A3 | Bugs confirmed by running the code (2026-11-28): (1) `None` → `TypeError: can't subtract offset-naive and offset-aware datetimes`; (2) `+05:30` 09:00 vs `+08:00` 10:00 on the same day returned `['X','Y']`, expected `['Y','X']`; (3) a contact 14 days 23 hours old is not flagged. | Checked by script, not just by reading the code. | Verified |
| A4 | Found by reading the code, not yet run: a timestamp with no offset, or a `today` with no timezone, also crashes; the docstring's UTC claim is false; stage matching is case-sensitive; `test_no_shared_state` doesn't test shared state; two tests depend on the wall clock; the mixed-offset test passes only because its dates are a day apart. | Read through the code. | Verified by running the code: naive timestamp and naive `today` both raise TypeError; lowercase "closed - lost" is returned as open. |
| A5 | Questions for the teammate: is the cutoff ≥14 or >14 days? Do None deals sort first or last? Is any stage that isn't Closed treated as open? Should a timestamp with no offset be read as UTC? | The spec leaves these open. | Open |
| A7 | `reference_fix.py` (reviewer's suggested fix) ships alongside, used only to prove the new tests are correct (`FIX_MODULE=reference_fix … --runxfail` → 8 passed). Assumes `None` sorts first. | Without it, an xfail test could be failing for the wrong reason. | Proposed |
| A8 | Ranking: crash on known data > wrong order > boundary > misleading docstring > weak tests > clock-dependent tests > naive inputs (not in the stated data). Case-sensitive stage matching is left as an open question, not a bug: the spec lists exact stage names. | Severity = how likely on real data × how wrong the result. | Proposed |
| A9 | pytest 9.2.0 installed into `.venv` (dev only). | Needed to run the tests. | Done |
| A6 | Tests that expose bugs are marked `xfail(strict=True)` so the suite documents them without hiding them. | Shows the failure clearly and will flag when a fix lands. | Proposed |

### Changes log
- 2026-11-29: User confirmed the merge decision (U3); A2 moved to user decisions.
- 2026-11-29: User set the time taken: ~30 min.
- 2026-11-29: **Correction.** Independent review showed the 2026-11-28 claim ("a mutant that ignores offsets fails it") only held against the PR's `.days` floor: a mutant of the *fixed* code that drops offsets passed. Added `test_offset_is_respected_near_the_14_day_boundary` (14 d 2 h; xfail vs PR for BUG 3); the offset-dropping mutant of `reference_fix` now fails it. Results: PR 8 passed + 5 xfailed; reference 9 passed. The merge decision (A2) and ranking (A8) remain AI proposals awaiting the user.
- 2026-11-29: Final AI log recut to 76 words counting labels and numbers (review found it over 80 that way).
- 2026-11-29: Folder reorganised (user-approved layout): PR files → `pr/` (checksums unchanged), `reference_fix.py` → `reference/`, `conftest.py` added for imports; README added. Results unchanged: PR 8 passed + 4 xfailed; reference 8 passed; `pr/test_fix.py` 4 passed. `review.md` code block re-synced with `test_review.py`.
- 2026-11-28: PR tests run: 4 passed (claim confirmed). Probes confirmed bugs 1–3 and A4 items.
- 2026-11-28: AI error caught: `test_offset_is_respected_for_staleness` first used a contact 14 d 2 h old, so it also failed on BUG 3 against the PR. Moved to 15 d 2 h; a mutant that ignores offsets fails it, the PR passes it.
- 2026-11-28: Final run: PR → 8 passed, 4 xfailed; reference fix → 8 passed (with --runxfail); original `fix.py`/`test_fix.py` unchanged.
- 2026-11-28: Review trimmed to 186 prose words (verification moved here).
