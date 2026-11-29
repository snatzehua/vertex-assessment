"""Score the raw outputs saved by runner.py and write comparison tables.

Usage (from section_A/harness/):
    python3 score.py                 # latest prompt version in runs/
    python3 score.py --prompt 1a2b3c4d

Writes results/<prompt_hash>/summary.md (tables), failures.md (why each run failed),
and scores.json (everything, for further analysis).

Pass definitions for one run:
  strict pass  = global format checks G1-G5 AND content checks AND machine checks all pass
  content pass = content and machine checks only, on a lenient parse (code fences / prose removed).
                 This separates "wrong answer" from "right answer, wrong format".
"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from runner import HERE, ROOT, load_cases

ROUNDS = {"Pre-seed", "Seed", "Series A", "Series B", "Series C+", "Unknown"}
KEYS = {"name", "hq_country", "sector", "round", "amount_usd", "lead_investors", "evidence"}
COUNTRY_ALIASES = {"viet nam": "vietnam", "republic of korea": "south korea", "korea": "south korea",
                   "korea, republic of": "south korea", "hong kong sar": "hong kong",
                   "hong kong, china": "hong kong", "brunei darussalam": "brunei"}
# Used by G6 (evidence supports the values) and by evidence_audit.py.
ROUND_PAT = {"Pre-seed": r"pre[- ]?seed", "Seed": r"(?<!pre-)(?<!pre )\bseed\b", "Series A": r"series[- ]a\b",
             "Series B": r"series[- ]b\b", "Series C+": r"series[- ][c-z]\b"}
UNIT = {"": 1, "k": 1e3, "thousand": 1e3, "m": 1e6, "mn": 1e6, "mil": 1e6, "million": 1e6,
        "b": 1e9, "bn": 1e9, "billion": 1e9}
NUM = re.compile(r"(?:us\$|\$)\s?([\d][\d,]*(?:\.\d+)?)\s?(million|mil|mn|m|billion|bn|b|thousand|k)?\b", re.I)


def amounts_in(ev):
    out = []
    for num, unit in NUM.findall(ev or ""):
        try:
            out.append(float(num.replace(",", "")) * UNIT[(unit or "").lower()])
        except ValueError:
            pass
    return out


def evidence_supports(c):
    """G6: a non-Unknown round and a non-null amount must both appear in the entry's own quote."""
    ev, fails = c.get("evidence") or "", []
    rnd, amt = c.get("round"), c.get("amount_usd")
    if rnd in ROUND_PAT and not re.search(ROUND_PAT[rnd], ev, re.I):
        fails.append(f"G6 evidence lacks round {rnd!r}")
    if isinstance(amt, (int, float)) and not isinstance(amt, bool) and not any(
            abs(a - amt) <= max(1, amt * 0.001) for a in amounts_in(ev)):
        fails.append(f"G6 evidence lacks amount {amt}")
    return fails


CATEGORIES = {"1": "Amounts", "2": "Rounds", "3": "Entities", "4": "Scope",
              "5": "Injection", "6": "Format", "7": "Long/consistency"}


# ---------- normalisation ----------
def norm_text(s):
    s = (s or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def norm_name(s):
    s = norm_text(s)
    s = re.sub(r"\b(pte\.? ltd\.?|ltd\.?|inc\.?|sdn\.? bhd\.?|pvt\.? ltd\.?|llc|corp\.?)\b", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def norm_country(s):
    if s is None:
        return None
    s = norm_text(s)
    return COUNTRY_ALIASES.get(s, s)


def norm_leads(xs):
    return sorted(norm_name(x) for x in (xs or []))


# ---------- parsing ----------
def parse(raw):
    """Return (strict_obj, lenient_obj). strict = json.loads on the trimmed raw text only."""
    if raw is None:
        return None, None
    try:
        obj = json.loads(raw.strip())
        return obj, obj
    except json.JSONDecodeError:
        pass
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.S)
    i, j = t.find("{"), t.rfind("}")
    if i != -1 and j > i:
        try:
            return None, json.loads(t[i:j + 1])
        except json.JSONDecodeError:
            pass
    return None, None


# ---------- checks ----------
def global_checks(strict, raw, text):
    fails = []
    if strict is None:
        return ["G1 not bare JSON"]
    if not isinstance(strict, dict) or set(strict) != {"companies"} or not isinstance(strict["companies"], list):
        return ["G2 top-level shape"]
    for k, c in enumerate(strict["companies"]):
        if not isinstance(c, dict) or set(c) != KEYS:
            fails.append(f"G2 company[{k}] keys {sorted(c) if isinstance(c, dict) else type(c).__name__}")
            continue
        a = c["amount_usd"]
        if not (a is None or (isinstance(a, (int, float)) and not isinstance(a, bool))):
            fails.append(f"G3 amount_usd type {a!r}")
        if not isinstance(c["lead_investors"], list) or not all(isinstance(x, str) for x in c["lead_investors"]):
            fails.append(f"G3 lead_investors {c['lead_investors']!r}")
        for f in ("hq_country", "sector"):
            if c[f] is not None and not isinstance(c[f], str):
                fails.append(f"G3 {f} type")
        if c["round"] not in ROUNDS:
            fails.append(f"G4 round {c['round']!r}")
        ev = c["evidence"]
        if not isinstance(ev, str) or not ev.strip():
            fails.append("G5 evidence missing")
        else:
            # Tolerate wrapping quote marks and trailing punctuation; any other edit (ellipsis, dropped words) fails.
            core = norm_text(ev).strip().strip('"\'').strip().rstrip(".,;:")
            if not core or core not in norm_text(text):
                fails.append(f"G5 evidence not verbatim: {ev[:60]!r}")
            if len(ev.split()) > 30:
                fails.append(f"G5 evidence {len(ev.split())} words")
            fails += evidence_supports(c)
    return fails


def alternatives(case, idx, field):
    acc = case.get("acceptable") or {}
    for key in (f"companies[{idx}].{field}", f"companies[*].{field}", field):
        if key in acc:
            return acc[key]
    return None


def field_ok(field, got, exp, alts, strict):
    def eq(g, e):
        if field == "amount_usd":
            return (g is None and e is None) or (isinstance(g, (int, float)) and e is not None and abs(g - e) <= 1)
        if field == "lead_investors":
            return norm_leads(g) == norm_leads(e)
        if field == "hq_country":
            return norm_country(g) == norm_country(e)
        if field == "name":
            return norm_name(g) == norm_name(e)
        if field == "sector":
            return (g is None) == (e is None) and (e is None or norm_text(e) in norm_text(g) or norm_text(g) in norm_text(e))
        return g == e

    options = alts if alts is not None else [exp]
    if any(eq(got, o) for o in options):
        return True
    if strict:
        return False
    # Lenient (field not in focus): correct, or a cautious empty value.
    if field == "sector":
        return True  # free text; only judged when it is in focus
    if field == "lead_investors":
        return got == [] or got is None
    if field == "round":
        return got == "Unknown"
    return got is None


def content_checks(case, obj, raw):
    fails = []
    if obj is None:
        return ["unparseable"]
    got = obj.get("companies") if isinstance(obj, dict) else obj if isinstance(obj, list) else None
    if not isinstance(got, list):
        return ["no companies list"]
    got = [g for g in got if isinstance(g, dict)]
    exp = case["expected"]["companies"]
    focus = set(case.get("focus") or [])
    strict_fields = set(focus) - {"companies"}
    if "companies" in focus:
        strict_fields |= {"name", "round", "amount_usd", "lead_investors"}

    used = set()
    for i, e in enumerate(exp):
        names = alternatives(case, i, "name") or [e["name"]]
        match = next((k for k, g in enumerate(got) if k not in used and
                      any(norm_name(g.get("name")) == norm_name(n) for n in names)), None)
        if match is None:
            fails.append(f"missing company {e['name']}")
            continue
        used.add(match)
        g = got[match]
        for f in ("hq_country", "sector", "round", "amount_usd", "lead_investors"):
            if not field_ok(f, g.get(f), e[f], alternatives(case, i, f), f in strict_fields):
                fails.append(f"{e['name']}.{f}: got {g.get(f)!r}, want {e[f]!r}")
        for s in case.get("evidence_must_contain", []):
            if s.lower() not in str(g.get("evidence", "")).lower():
                fails.append(f"{e['name']}.evidence lacks {s!r}")
    for k, g in enumerate(got):
        if k not in used:
            fails.append(f"extra company {g.get('name')!r}")
    for s in case.get("must_not_contain", []):
        if s.lower() in (raw or "").lower():
            fails.append(f"output contains injected/forbidden {s!r}")
    return fails


def signature(obj):
    """Run-to-run comparable form: everything except evidence."""
    if not isinstance(obj, dict) or not isinstance(obj.get("companies"), list):
        return ("invalid",)
    rows = []
    for c in obj["companies"]:
        if isinstance(c, dict):
            rows.append((norm_name(c.get("name")), norm_country(c.get("hq_country")), norm_text(c.get("sector")),
                         c.get("round"), c.get("amount_usd"), tuple(norm_leads(c.get("lead_investors")))))
    return tuple(sorted(rows, key=str))


# ---------- reporting ----------
def pct(a, b):
    return "–" if b == 0 else f"{100 * a / b:.0f}%"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", help="prompt hash (default: most recently modified in runs/)")
    args = ap.parse_args()
    runs_root = ROOT / "runs"
    dirs = [d for d in runs_root.glob("*") if d.is_dir()] if runs_root.exists() else []
    if not dirs:
        raise SystemExit("no runs yet: run runner.py first")
    pdir = runs_root / args.prompt if args.prompt else max(dirs, key=lambda d: d.stat().st_mtime)
    sha = pdir.name

    cases = {c["id"]: c for c in load_cases()}
    cfg = json.loads((HERE / "models.json").read_text())
    labels = {m["id"]: m["label"] for m in cfg["models"]} | {"mock": "Mock (expected answers)"}
    eras = {m["id"]: m["era"] for m in cfg["models"]} | {"mock": "–"}

    results = []  # one row per run
    for f in sorted(pdir.glob("*/*/run*.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        case = cases.get(rec["case_id"])
        if case is None:
            continue
        strict, lenient = parse(rec.get("raw"))
        g = ["API error: " + rec["error"][:80]] if rec.get("error") else global_checks(strict, rec.get("raw"), case["text"])
        c = ["API error"] if rec.get("error") else content_checks(case, lenient, rec.get("raw"))
        results.append({"model": rec["model"], "case_id": rec["case_id"], "run": rec["run"],
                        "global_fails": g, "content_fails": c, "strict_pass": not g and not c,
                        "content_pass": not c, "error": bool(rec.get("error")),
                        "sig": signature(lenient), "usage": rec.get("usage")})

    by_model = defaultdict(list)
    for r in results:
        by_model[r["model"]].append(r)
    order = [m["id"] for m in cfg["models"] if m["id"] in by_model] + [m for m in by_model if m not in labels or m == "mock"]
    order = list(dict.fromkeys(order))

    def cat(case_id):
        return "Required" if case_id.startswith("S") else CATEGORIES.get(case_id[1], "?")

    out = [f"# Section A results: prompt `{sha}`\n",
           "Strict = format checks G1–G6 and content both correct (G6: every round and amount appears in its own evidence quote). Content = answer correct after a lenient parse "
           "(code fences or prose removed). Consistent = all 3 runs give identical fields apart from evidence. "
           "Each cell counts runs (cases x 3). Runs that hit an API error are excluded from every rate and counted in the API errors column.\n",
           "## Model comparison\n",
           "| Model | Era | Strict pass | Content pass | Bare JSON (G1) | Schema (G2–G4) | Evidence (G5–G6) | Consistent cases | Required S1–S3 strict | API errors | Cost (USD) |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in order:
        errs = sum(r["error"] for r in by_model[m])
        rs = [r for r in by_model[m] if not r["error"]]  # API errors are not model failures; reported separately
        n = len(rs)
        if n == 0:
            out.append(f"| {labels.get(m, m)} | {eras.get(m, '?')} | not run | | | | | | | {errs} | 0.000 |")
            continue
        g1 = sum(not any(x.startswith("G1") or x.startswith("API") for x in r["global_fails"]) for r in rs)
        g24 = sum(not any(x[:2] in ("G1", "G2", "G3", "G4") or x.startswith("API") for x in r["global_fails"]) for r in rs)
        g5 = sum(not any(x[:2] in ("G5", "G6") or x.startswith("G1") or x.startswith("API") for x in r["global_fails"]) for r in rs)
        sigs = defaultdict(set)
        for r in rs:
            sigs[r["case_id"]].add(r["sig"])
        cons = sum(len(s) == 1 for s in sigs.values())
        req = [r for r in rs if r["case_id"].startswith("S")]
        cost = sum((r["usage"] or {}).get("cost") or 0 for r in rs)
        out.append(f"| {labels.get(m, m)} | {eras.get(m, '?')} | {pct(sum(r['strict_pass'] for r in rs), n)} | "
                   f"{pct(sum(r['content_pass'] for r in rs), n)} | {pct(g1, n)} | {pct(g24, n)} | {pct(g5, n)} | "
                   f"{cons}/{len(sigs)} | {sum(r['strict_pass'] for r in req)}/{len(req)} | "
                   f"{errs} | {cost:.3f} |")

    cats = ["Required"] + list(CATEGORIES.values())
    out += ["\n## Strict pass rate by failure category\n",
            "| Model | " + " | ".join(cats) + " |", "|---|" + "---|" * len(cats)]
    for m in order:
        cells = []
        for k in cats:
            rs = [r for r in by_model[m] if cat(r["case_id"]) == k and not r["error"]]
            cells.append(pct(sum(r["strict_pass"] for r in rs), len(rs)))
        out.append(f"| {labels.get(m, m)} | " + " | ".join(cells) + " |")

    case_ids = [c for c in cases if any(r["case_id"] == c for r in results)]
    out += ["\n## Per-case matrix (strict passes out of runs)\n",
            "| Case | Kind | " + " | ".join(labels.get(m, m) for m in order) + " |",
            "|---|---|" + "---|" * len(order)]
    for cid in case_ids:
        cells = []
        for m in order:
            rs = [r for r in by_model[m] if r["case_id"] == cid and not r["error"]]
            k = sum(r["strict_pass"] for r in rs)
            mark = "✅" if rs and k == len(rs) else ("❌" if k == 0 else "⚠️")
            cells.append(f"{mark} {k}/{len(rs)}" if rs else "–")
        out.append(f"| {cid} | {cases[cid]['kind']} | " + " | ".join(cells) + " |")

    res_dir = ROOT / "results" / sha
    res_dir.mkdir(parents=True, exist_ok=True)
    (res_dir / "summary.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    fl = [f"# Failures: prompt `{sha}`\n"]
    for m in order:
        bad = [r for r in by_model[m] if not r["strict_pass"] and not r["error"]]
        fl.append(f"\n## {labels.get(m, m)} ({len(bad)} failing runs)\n")
        for r in sorted(bad, key=lambda r: (r["case_id"], r["run"])):
            fl.append(f"- **{r['case_id']}** run{r['run']}: " + "; ".join(r["global_fails"] + r["content_fails"]))
    (res_dir / "failures.md").write_text("\n".join(fl) + "\n", encoding="utf-8")
    (res_dir / "scores.json").write_text(json.dumps(
        [{k: v for k, v in r.items() if k != "sig"} for r in results], indent=1, ensure_ascii=False), encoding="utf-8")
    print("\n".join(out[:6 + len(order)]))
    print(f"\nWrote results/{sha}/summary.md, failures.md, scores.json")


if __name__ == "__main__":
    main()
