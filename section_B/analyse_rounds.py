"""Section B: Which sector raised the most money in Q3 2026 (July to September)?

Plain Python 3 (standard library only). Run from section_B/:
    python3 analyse_rounds.py

Reads data/rounds.csv and writes:
  output/rounds_clean.csv   every input row with normalised fields, USD amount, flags and a `counted` column (nothing deleted)
  output/report.md          every change made, the duplicate and outlier checks, totals and sensitivity

Decisions (see ai_log.md):
  - Rates given in the brief: 1 SGD = 0.77 USD, 1 INR = 0.012 USD.
  - Q3 2026 = 2026-07-01 to 2026-09-30 inclusive.
  - Duplicates (same company, round and USD amount, dates <= 7 days apart) are counted ONCE. The other report is
    kept in rounds_clean.csv with counted=False. Keeper: earliest date; on a tie, an independent outlet beats a
    press release; then file order.
  - Company matching normalises capitalisation (and drops a trailing legal suffix such as "Pte Ltd"). It does NOT
    remove spaces or hyphens, so "Kopi Pay", "KopiPay" and "Kopi-Pay" stay separate entities: similar names are
    not proof of the same company. Names that match only once spaces/hyphens are removed are listed for review.
    Entity resolution by name is a workaround: the export should carry a stable company ID upstream.
  - Outliers are FLAGGED and KEPT (user decision: include LedgerLeaf, cite it, recommend checking the article).
"""
import csv
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATES = {"USD": Decimal("1"), "SGD": Decimal("0.77"), "INR": Decimal("0.012")}
Q3_START, Q3_END = date(2026, 7, 1), date(2026, 9, 30)
DUP_WINDOW_DAYS = 7          # same round reported by several outlets lands within days
REVIEW_WINDOW_DAYS = 30      # wider net for "possible duplicates" (listed, never removed)
LEGAL_SUFFIX = re.compile(r"\s+(pte\.? ltd\.?|pvt\.? ltd\.?|sdn\.? bhd\.?|ltd\.?|inc\.?|llc|corp\.?)$")
STAGE_CEILING_USD = {"Pre-seed": Decimal("5e6"), "Seed": Decimal("25e6")}  # outlier rule (assumption)


def money(x):
    return f"${x / Decimal(1_000_000):,.2f}M"


def parse_date(raw):
    """Return (date, note). ISO YYYY-MM-DD, or DD/MM/YYYY when the day > 12 makes it unambiguous."""
    s = raw.strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        y, m, d = map(int, s.split("-"))
        return date(y, m, d), None
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", s)
    if m:
        a, b, y = map(int, m.groups())
        if a > 12 and b <= 12:
            return date(y, b, a), f"'{raw}' is DD/MM/YYYY (first part {a} > 12, so it can't be a month)"
        if b > 12 and a <= 12:
            return date(y, a, b), f"'{raw}' is MM/DD/YYYY (second part {b} > 12, so it can't be a month)"
        raise ValueError(f"ambiguous date '{raw}': both parts could be a month; needs a human decision")
    raise ValueError(f"unrecognised date format '{raw}'")


def norm_company(name):
    """Capitalisation + trailing legal suffix only. Spaces and hyphens are deliberately left alone."""
    return LEGAL_SUFFIX.sub("", name.strip().casefold())


def loose_key(name):
    """Review-only key: also ignores spaces and hyphens. Never used to merge rows."""
    return re.sub(r"[\s\-]", "", norm_company(name))


def keeper_order(r):
    return (r["date_iso"], r["source"].casefold() == "press release", r["row"])


def main():
    with open(HERE / "data" / "rounds.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    changes = defaultdict(list)

    # 1. Validate
    cols = list(rows[0].keys())
    blanks = [(i + 1, k) for i, r in enumerate(rows) for k, v in r.items() if not (v or "").strip()]
    unknown_ccy = sorted({r["currency"] for r in rows} - set(RATES))
    if blanks or unknown_ccy:
        raise SystemExit(f"validation failed: blanks={blanks} unknown currencies={unknown_ccy}")

    # 2. Normalise. Sector labels: case-insensitive; canonical label = most frequent spelling
    by_key = defaultdict(Counter)
    for r in rows:
        by_key[r["sector"].strip().casefold()][r["sector"].strip()] += 1
    canonical = {k: c.most_common(1)[0][0] for k, c in by_key.items()}

    for i, r in enumerate(rows, start=1):
        r["row"], r["csv_line"] = i, i + 1
        d, note = parse_date(r["date"])
        r["date_iso"] = d.isoformat()
        if note:
            changes["dates"].append(f"- Row {i} (line {i + 1}, {r['company']}): date {note} → `{d.isoformat()}`.")
        r["in_q3_2026"] = Q3_START <= d <= Q3_END
        sec = canonical[r["sector"].strip().casefold()]
        if sec != r["sector"]:
            changes["sectors"].append(f"- Row {i} (line {i + 1}, {r['company']}): sector `{r['sector']}` → `{sec}`.")
        r["sector_norm"] = sec
        r["company_norm"] = norm_company(r["company"])
        if LEGAL_SUFFIX.search(r["company"].strip().casefold()):
            changes["companies"].append(
                f"- Row {i} (line {i + 1}): `{r['company']}` matched as `{r['company_norm']}` "
                f"(legal suffix dropped for matching only; original name kept).")
        amt, rate = Decimal(r["amount"]), RATES[r["currency"]]
        r["rate_to_usd"] = rate
        r["amount_usd"] = (amt * rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        if r["currency"] != "USD":
            changes["currency"].append(
                f"- Row {i} (line {i + 1}, {r['company']}): {amt:,} {r['currency']} × {rate} = "
                f"{r['amount_usd']:,} USD ({money(r['amount_usd'])}).")

    # 3. Duplicates, across ALL rows (a pair straddling a quarter boundary is still caught)
    def gap(x, y):
        return abs((date.fromisoformat(x["date_iso"]) - date.fromisoformat(y["date_iso"])).days)

    pairs = [(rows[a], rows[b]) for a in range(len(rows)) for b in range(a + 1, len(rows))]
    dup_pairs, review = [], []
    for x, y in pairs:
        same_entity = x["company_norm"] == y["company_norm"]
        if same_entity and x["round"] == y["round"] and x["amount_usd"] == y["amount_usd"] and gap(x, y) <= DUP_WINDOW_DAYS:
            dup_pairs.append((x, y))
        elif same_entity and x["round"] == y["round"] and gap(x, y) <= REVIEW_WINDOW_DAYS:
            review.append((x, y, "same company and round, different amount or dates further apart"))
        elif not same_entity and loose_key(x["company"]) == loose_key(y["company"]):
            review.append((x, y, "names differ only by spaces/hyphens: NOT merged (needs a company ID)"))
    # group pairs into clusters, keep one row per cluster
    cluster = {}
    for x, y in dup_pairs:
        c = cluster.get(x["row"]) or cluster.get(y["row"]) or set()
        c |= {x["row"], y["row"]}
        for n in c:
            cluster[n] = c
    groups = {frozenset(c) for c in cluster.values()}
    by_row = {r["row"]: r for r in rows}
    for r in rows:
        r["counted"], r["duplicate_of_row"], r["outlier_flag"] = True, "", False
    kept_groups = []
    for g in sorted(groups, key=min):
        members = sorted((by_row[n] for n in g), key=keeper_order)
        keep = members[0]
        for m in members[1:]:
            m["counted"], m["duplicate_of_row"] = False, keep["row"]
        kept_groups.append((keep, members[1:]))

    # 4. Outliers (counted Q3 rows)
    q3 = [r for r in rows if r["in_q3_2026"]]
    q3c = [r for r in q3 if r["counted"]]
    outliers = []
    for r in q3c:
        reasons = []
        ceil = STAGE_CEILING_USD.get(r["round"])
        if ceil is not None and r["amount_usd"] > ceil:
            reasons.append(f"{money(r['amount_usd'])} is above the {money(ceil)} plausibility ceiling for a {r['round']} round")
        others = sum(o["amount_usd"] for o in q3c if o is not r)
        if r["amount_usd"] > others:
            reasons.append(f"it is larger than all {len(q3c) - 1} other counted Q3 rounds combined ({money(others)})")
        if reasons:
            srcs = {o["source"] for o in rows if o["company_norm"] == r["company_norm"]}
            if len(srcs) == 1:
                reasons.append(f"it is reported by a single source ({next(iter(srcs))})")
            outliers.append((r, reasons))
        r["outlier_flag"] = bool(reasons)

    # 5. Totals and sensitivity
    def totals(rs):
        t = defaultdict(Decimal)
        for r in rs:
            t[r["sector_norm"]] += r["amount_usd"]
        return sorted(t.items(), key=lambda kv: -kv[1])

    headline = totals(q3c)
    scen = [("Duplicates counted once, LedgerLeaf kept (**slide figure**)", headline),
            ("Duplicates counted twice (raw export)", totals(q3))]
    for o, _ in outliers:
        scen += [(f"{o['company']} excluded", totals([r for r in q3c if r is not o])),
                 (f"{o['company']} = {money(o['amount_usd'] / 10)} (if ×10 typo)",
                  totals([dict(r, amount_usd=r["amount_usd"] / 10) if r is o else r for r in q3c])),
                 (f"{o['company']} = {money(o['amount_usd'] / 100)} (if ×100 typo)",
                  totals([dict(r, amount_usd=r["amount_usd"] / 100) if r is o else r for r in q3c]))]

    # 6. rounds_clean.csv (nothing deleted)
    out_cols = ["row", "csv_line"] + cols + ["date_iso", "in_q3_2026", "sector_norm", "company_norm",
                                             "rate_to_usd", "amount_usd", "counted", "duplicate_of_row", "outlier_flag"]
    with open(HERE / "output" / "rounds_clean.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    # 7. report.md
    top, second = headline[0], headline[1]
    counts_all = Counter(r["sector_norm"] for r in q3c)
    dropped_usd = sum(r["amount_usd"] for r in q3 if not r["counted"])
    L = ["# Section B: Data processing report", "",
         "Generated by `analyse_rounds.py` from `data/rounds.csv`. Every input row stays in `output/rounds_clean.csv`; "
         "rows not counted are marked `counted=False`, never deleted.", "",
         "## Answer (as it would go on the slide)", "",
         f"**{top[0]}: {money(top[1])} raised in Q3 2026** (Jul–Sep; {counts_all[top[0]]} of the {len(q3c)} counted Q3 rounds; USD at the given rates).", "",
         f"Runner-up: {second[0]}, {money(second[1])}. ⚠️ Includes {len(outliers)} flagged outlier(s) (section 4): "
         "verify before presenting.", "",
         "## 1. Validation", "",
         f"- {len(rows)} rows, columns: {', '.join(f'`{c}`' for c in cols)}.",
         "- No blank cells. Currencies present: " + ", ".join(sorted({r['currency'] for r in rows})) +
         " (all covered by the given rates).", "",
         "## 2. Changes made", "",
         "### Dates normalised to ISO (YYYY-MM-DD)"] + (changes["dates"] or ["No changes."]) + [
         f"All other {len(rows) - len(changes['dates'])} dates were already ISO.", "",
         "### Quarter filter",
         f"Q3 2026 = {Q3_START} to {Q3_END} inclusive. {len(q3)} of {len(rows)} rows are in Q3. Outside Q3:"] + [
         f"- Row {r['row']} (line {r['csv_line']}, {r['company']}): {r['date_iso']}" for r in rows if not r["in_q3_2026"]] + [
         "", "### Sector labels normalised (case-insensitive; canonical = most frequent spelling)"] + (
         changes["sectors"] or ["No changes."]) + [
         "", "### Currency converted to USD (rates from the brief: 1 SGD = 0.77 USD, 1 INR = 0.012 USD)"] + (
         changes["currency"] or ["No changes."]) + [
         f"The other {len(rows) - len(changes['currency'])} rows are already USD (rate 1). Results are rounded to whole dollars.", "",
         "### Company names (matching only; original names kept)",
         "Names are compared case-insensitively, with a trailing legal suffix dropped. **Spaces and hyphens are not "
         "normalised**, so names such as `Kopi Pay` / `KopiPay` / `Kopi-Pay` are treated as different companies."] + (
         changes["companies"] or ["No changes."]) + [
         "", "## 3. Duplicates", "",
         f"Every pair of the {len(rows)} rows was compared ({len(pairs)} pairs), not only Q3. A pair is a **duplicate** when "
         f"it has the same company (as matched above), the same round, the same USD amount, and dates within "
         f"{DUP_WINDOW_DAYS} days. Each duplicate is **counted once**. Keeper: earliest date; on a tie, an independent "
         "outlet over a press release; then file order.", ""]
    if kept_groups:
        L += ["| Company | Round | Amount | Counted (kept) | Not counted | Sector affected |", "|---|---|---|---|---|---|"]
        for keep, rest in kept_groups:
            L.append(f"| {keep['company']} | {keep['round']} | {money(keep['amount_usd'])} | row {keep['row']}: "
                     f"{keep['date_iso']}, {keep['source']} | " +
                     "; ".join(f"row {m['row']}: `{m['company']}`, {m['date_iso']}, {m['source']}" for m in rest) +
                     f" | {keep['sector_norm']} |")
        L += ["", f"Effect: **{money(dropped_usd)}** of double-counting removed from Q3 totals."]
    else:
        L.append("No duplicates found.")
    L += ["", f"**Possible duplicates for review (not removed):** same company and round within {REVIEW_WINDOW_DAYS} days "
              "but a different amount, or names that differ only by spaces/hyphens."]
    L += [f"- Rows {x['row']} & {y['row']} (`{x['company']}` / `{y['company']}`): {why}." for x, y, why in review] or ["- None found."]
    L += ["", "### Limitation: matching companies by name is an upstream data issue",
          "This normalisation shouldn't be needed. Deduplicating by name is a workaround for an export that has no "
          "stable company identifier: two real companies can share a name, and one company can appear under several "
          "spellings. The fix belongs upstream in data engineering: give each company and each round a stable ID "
          "(and canonical names) at ingestion, and deduplicate source reports there. Until then, matching here is "
          "deliberately conservative (capitalisation and legal suffixes only), and anything looser is listed for "
          "human review rather than merged.", "",
          "## 4. Outlier check", "",
          "Rules (assumptions): a round above a stage plausibility ceiling (" +
          ", ".join(f"{k} > {money(v)}" for k, v in STAGE_CEILING_USD.items()) +
          "), or a single round larger than all other counted Q3 rounds combined. **Outliers are kept** (decision) and "
          "flagged (`outlier_flag`).", ""]
    for r, reasons in outliers:
        L += [f"- **Row {r['row']} (line {r['csv_line']}), {r['company']}: {r['round']}, {money(r['amount_usd'])} "
              f"({r['source']}).** Flagged because " + "; ".join(reasons) + ".",
              "  - **Recommendation:** check the source article before this figure is presented. "
              "The article isn't in the export, so it can't be verified here."]
    if not outliers:
        L.append("No outliers found.")
    counts = Counter(r["sector_norm"] for r in q3c)
    L += ["", "## 5. Q3 2026 totals by sector (slide basis)", "",
          "| Rank | Sector | Rounds | USD total |", "|---|---|---|---|"]
    L += [f"| {k} | {s} | {counts[s]} | {money(v)} |" for k, (s, v) in enumerate(headline, 1)]
    L += ["", "## 6. Sensitivity: how each decision changes the answer", "",
          "| Scenario | Winner | Total | Runner-up |", "|---|---|---|---|"]
    L += [f"| {n} | **{t[0][0]}** | {money(t[0][1])} | {t[1][0]} {money(t[1][1])} |" for n, t in scen]
    L += ["", "## 7. Row-level detail", "", "See `output/rounds_clean.csv` (one row per input row, with every derived field)."]
    (HERE / "output" / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"Answer: {top[0]}: {money(top[1])} (runner-up {second[0]} {money(second[1])})")
    print(f"Q3 rows {len(q3)}/{len(rows)}, counted {len(q3c)}; duplicate groups {len(kept_groups)}; "
          f"review items {len(review)}; outliers {len(outliers)}")
    for n, t in scen:
        print(f"  {n:62} {t[0][0]:10} {money(t[0][1])}")


if __name__ == "__main__":
    main()
