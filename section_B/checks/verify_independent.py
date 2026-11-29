"""Independent check of analyse_rounds.py. Written separately: no shared code, different date parsing
(strptime), dict-keyed dedupe, float arithmetic. Compares its sector totals with rounds_clean.csv.

Run from section_B/ after analyse_rounds.py:  python3 checks/verify_independent.py
"""
import csv
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

B = Path(__file__).resolve().parent.parent  # section_B

RATE = {"USD": 1.0, "SGD": 0.77, "INR": 0.012}
START, END = date(2026, 7, 1), date(2026, 9, 30)


def parse(s):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(s)


rows = list(csv.DictReader(open(B / "data" / "rounds.csv", encoding="utf-8")))
q3 = [r for r in rows if START <= parse(r["date"]) <= END]

# Earliest report first; on the same day an outlet beats a press release.
seen, mine, skipped = {}, defaultdict(float), []
for r in sorted(q3, key=lambda r: (parse(r["date"]), r["source"] == "Press release")):
    usd = float(r["amount"]) * RATE[r["currency"]]
    key = (r["company"].lower().removesuffix(" pte ltd"), r["round"], round(usd))
    if key in seen and (parse(r["date"]) - seen[key]).days <= 7:
        skipped.append(f"{r['company']} ({r['source']})")
        continue
    seen[key] = parse(r["date"])
    mine[r["sector"].lower()] += usd

theirs = defaultdict(int)
counted = [r for r in csv.DictReader(open(B / "output" / "rounds_clean.csv", encoding="utf-8"))
           if r["in_q3_2026"] == "True" and r["counted"] == "True"]
for r in counted:
    theirs[r["sector_norm"].lower()] += int(r["amount_usd"])

print(f"{'sector':12}{'independent':>14}{'script':>14}")
ok = set(mine) == set(theirs) and len(seen) == len(counted)
for s, v in sorted(mine.items(), key=lambda kv: -kv[1]):
    ok &= abs(v - theirs[s]) < 1
    print(f"{s:12}{v / 1e6:>13.2f}M{theirs[s] / 1e6:>13.2f}M")
print(f"rounds counted: {len(seen)} vs {len(counted)}; not counted: {', '.join(skipped)}")

raw = sum(float(r["amount"]) * RATE[r["currency"]] for r in q3)
print(f"reconcile: all Q3 rows {raw / 1e6:.2f}M - duplicates {(raw - sum(mine.values())) / 1e6:.2f}M "
      f"= {sum(mine.values()) / 1e6:.2f}M")
print(f"LedgerLeaf: {250e6 / mine['fintech']:.0%} of Fintech, {250e6 / sum(mine.values()):.0%} of all counted Q3; "
      f"Fintech without it {(mine['fintech'] - 250e6) / 1e6:.2f}M")
print("MATCH" if ok else "MISMATCH")
raise SystemExit(0 if ok else 1)
