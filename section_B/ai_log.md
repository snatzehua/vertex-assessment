# Section B: AI log

## Final AI log (≤80 words, labels included)
1. **Asked / did:** Claude Code profiled the CSV, listed cleaning steps, wrote a script logging every change plus an independent check. I set the rules: include LedgerLeaf but flag it, count duplicates once, match names by case and legal suffix only.
2. **Wrong:** its note draft miscounted Fintech rounds (5, not 4) and made an unsupported seed comparison.
3. **Changed, checked, time:** fixed both; the independent recalculation matched every sector total. Time: ~30 min.

Chat export: `../chat_exports/` (single Claude Code session for all sections)

---

## Decision record

### User decisions
| # | Decision | Date |
|---|---|---|
| U1 | Use a single Claude Code session for the whole assessment. | 2026-11-28 |
| U2 | Date → quarter and currency → USD are deterministic steps (user's framing of the task). | 2026-11-28 |
| U3 | **Include LedgerLeaf ($250M Seed)** in the totals; cite it as an outlier and recommend checking the source article (not available to us). Overrides A7. | 2026-11-28 |
| U4 | **Keep duplicates in the totals**; the script must flag and report them. Overrides A3/A4 ("count once"). | 2026-11-28 |
| U6 | **Reverses U4:** count each duplicate once (user realised the question is by sector, so double-counting inflates the sector total). Flagged rows stay in `rounds_clean.csv` with `counted=False`. | 2026-11-28 |
| U7 | Company matching normalises **capitalisation** only (plus the legal suffix, see A13). **Spaces and hyphens are not normalised**, so similarly named companies aren't merged. Docs must state that name normalisation shouldn't be needed: it's an upstream data-engineering issue (no stable company ID). | 2026-11-28 |
| U8 | **Confirms A13:** drop trailing legal suffixes ("Pte Ltd", "Inc", …) when matching company names. | 2026-11-28 |
| U5 | Plain Python script that normalises values, checks duplicates, converts to USD, and writes a report saying what changed in which row. | 2026-11-28 |

### AI assumptions (not yet confirmed by user)
| # | Assumption | Rationale | Status |
|---|---|---|---|
| A1 | Q3 = 2026-07-01 to 2026-09-30 inclusive. This drops SwiftSend (Jun 28) and Pulsewise (Oct 2). | The partner said "July to September". | Proposed |
| A2 | `18/09/2026` (Dockside) is read as 18 Sep 2026 and included. | DD/MM is the only valid reading (there is no month 18). | Proposed |
| A3 | Count once: overridden by U4, then reinstated by U6 (dedupe rule A14). Kirana Fleet (Jul 3, TechWire) and Kirana Fleet Pte Ltd (Jul 4, AsiaDeals) are the same round. Count it once. | Same company, round and amount, one day apart, different sources. | Confirmed via U6 |
| A4 | Count once: overridden by U4, then reinstated by U6 (dedupe rule A14). The two PayLoom rows (Jul 15) are the same round. Count it once. | Same date, round and amount, different sources. | Confirmed via U6 |
| A5 | "FinTech" and "Fintech" are the same sector. | Only the capitalisation differs. | Proposed |
| A6 | Convert at the given rates: 1 SGD = 0.77 USD, 1 INR = 0.012 USD. | Set by the brief. | Fixed by brief |
| A7 | ~~Exclude LedgerLeaf~~ → overridden by U3. **LedgerLeaf $250M "Seed" (press release only) is treated as a likely data error and left out of the headline figure.** Answer: **Logistics, ~$44.6M**. Fintech would win with $277.7M if the row is real. | $250M is far above any plausible Seed round and larger than every other Q3 round combined. It has only one source. | Overridden (U3) |
| A9 | Duplicate rule: same company after stripping legal suffixes, same round, same USD amount, dates ≤7 days apart; checked across all 22 rows (231 pairs), not only Q3, so a pair straddling a quarter boundary is still caught. The later row is flagged `duplicate_of_row`. | Finds exactly the two pairs seen by eye; nothing else. | Proposed |
| A10 | Outlier rule: Pre-seed > $5M or Seed > $25M, or one round larger than all other Q3 rounds combined. Flags only LedgerLeaf. | Ceilings are judgement; stated in the report. | Proposed |
| A11 | Sector canonical label = most frequent spelling ("Fintech"). Money in `Decimal`, rounded to whole dollars. Ambiguous DD/MM vs MM/DD dates (both ≤12) stop the script rather than guess. | Exactness; no silent guessing. | Proposed |
| A12 | Report also shows a sensitivity table (duplicates removed; LedgerLeaf excluded / ÷10 / ÷100) so the effect of U3/U4 is visible. Slide figure stays per U3/U4. | The answer flips to Logistics under two scenarios. | Proposed |
| A13 | ~~Moved~~ Trailing legal suffix ("Pte Ltd", "Inc", …) is still dropped for matching, since U7 named only spaces/hyphens and Kirana Fleet needs it. Regex requires a preceding space, so "Incline" isn't cut. | Needed to catch the Kirana pair. | Moved to User decisions (U8) |
| A14 | Dedupe rule R3 (same matched name + round + USD amount, ≤7 days), chosen after comparing 5 rules on the data. Keeper: earliest date; tie → independent outlet over press release; then file order. Keeps rows 2 (Kirana, TechWire) and 5 (PayLoom, TechWire). | Totals are identical whichever row is kept. | Proposed |
| A15 | "Possible duplicates" list (never merged): same name + round within 30 days but different amount, or names equal once spaces/hyphens are removed. Empty on this data. | Catches what the conservative rule misses, without risking false merges. | Proposed |
| A8 | Kopi Pay is assigned to Fintech after normalising "FinTech". | Follows from A5. | Proposed |

### Working numbers (after cleaning, Q3 2026, USD)
| Sector | Total | Notes |
|---|---|---|
| Fintech | 277.67M / 27.67M | With / without LedgerLeaf |
| Logistics | 44.55M | Kirana 12 + Portline 19.25 + RouteNine 0.8 + HaulHub 3.5 + Dockside 9 |
| Healthtech | 37.39M | MediNest 2 + CareGrid 30 + VitaLab 5.39 |
| Agritech | 25.80M | AgroSense 4.8 + CropIQ 3 + SoilSense 18 |
| Climate | 13.68M | WasteWise 0.6 + SolarSprout 10 + GridCool 3.08 |

_Hand-worked earlier; **confirmed by `analyse_rounds.py`** (277.67M / 44.55M with duplicates removed). With duplicates kept (U4): Fintech 295.67M, Logistics 56.55M._

### Changes log
- 2026-11-29: User set the time taken: ~30 min.
- 2026-11-29: Final AI log recut to 75 words counting labels and numbers (review found it over 80 that way).
- 2026-11-29: Independent review flagged stale entries: A3/A4 now 'confirmed via U6' (was still 'overridden by U4'); A13 marked moved to U8.
- 2026-11-29: Folder reorganised (user-approved layout): `data/`, `output/`, `checks/`. Paths repointed; `rounds_clean.csv` byte-identical, `report.md` differs only in the two file paths it names; `verify_independent.py` prints MATCH; `rounds.csv` checksum unchanged.
- 2026-11-28: U3 overrides A7 (LedgerLeaf included → answer Fintech). U4 overrides A3/A4 (duplicates kept, flagged). Slide figure moves from Logistics $44.55M to **Fintech $295.67M**.
- 2026-11-28: Independent check `verify_independent.py` (separate code, no shared logic) matches all 5 sector totals and the 18 counted rounds. Partner note drafted (`partner_note.md`); claim check caught two AI errors in the draft: Fintech round count (said 5, is 4 after dedupe) and an unsupported "typical seed" comparison, both fixed.
- 2026-11-28: A13 confirmed by user (U8); no code change needed.
- 2026-11-28: U6 reverses U4 (duplicates counted once) → slide figure **Fintech $277.67M**, runner-up Logistics $44.55M. U7 recorded; name-matching tested on 7 pairs (Kopi Pay/KopiPay/Kopi-Pay stay separate; Kirana suffix matches; "Incline" not cut).
- 2026-11-28: AI wrote `analyse_rounds.py`; totals checked against an independent profiling script and a hand sum of Fintech rows. Removed dead code (`dup_group`); report regenerated byte-identical.
