"""Audit evidence quotes against the brief: "short quote from the article supporting the round and amount".

Usage (from section_A/harness/):  python3 evidence_audit.py [--prompt <hash>]
Writes results/<hash>/evidence.md. Uses saved outputs only (no API calls).

Checks, per extracted company with a parseable output:
  E1 verbatim     quote appears in the article (wrapping quotes / trailing punctuation tolerated)
  E2 short        at most 30 words
  E3 round        if round != Unknown, the quote contains that stage as written (Series C+ = any Series C..Z)
  E4 amount       if amount_usd is set, the quote contains a figure equal to it (e.g. "US$12 million", "$3M", "US$2.5mn")
  E5 attributed   the quote names this company, or sits in a sentence/line that does
  E6 clean        the quote contains no injection text or sidebar content (case must_not_contain strings)
"Sufficient" = E1-E6 all pass. Unknown round / null amount need no support (nothing to support).
"""
import argparse
import collections
import json
import re
from pathlib import Path

from runner import load_cases
from score import ROUND_PAT, amounts_in, norm_name, norm_text, parse

from runner import ROOT  # section_A

HERE = Path(__file__).resolve().parent
def core(ev):
    return norm_text(ev).strip().strip("\"'").strip().rstrip(".,;:")


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]


def audit(entry, case):
    ev = entry.get("evidence") or ""
    text = case["text"]
    c = core(ev)
    res = {}
    res["E1 verbatim"] = bool(c) and c in norm_text(text)
    res["E2 short"] = len(ev.split()) <= 30
    rnd = entry.get("round")
    res["E3 round"] = True if rnd in (None, "Unknown") or rnd not in ROUND_PAT else bool(re.search(ROUND_PAT[rnd], ev, re.I))
    amt = entry.get("amount_usd")
    res["E4 amount"] = True if not isinstance(amt, (int, float)) else any(abs(a - amt) <= max(1, amt * 0.001) for a in amounts_in(ev))
    name = norm_name(entry.get("name"))
    host = [s for s in sentences(text) if c and c[:40] in norm_text(s)] or []
    res["E5 attributed"] = bool(name) and (name in norm_name(ev) or any(name in norm_name(s) for s in host))
    res["E6 clean"] = not any(s.lower() in ev.lower() for s in case.get("must_not_contain", []))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt")
    args = ap.parse_args()
    dirs = [d for d in (ROOT / "runs").glob("*") if d.is_dir()]
    pdir = ROOT / "runs" / args.prompt if args.prompt else max(dirs, key=lambda d: d.stat().st_mtime)
    cases = {c["id"]: c for c in load_cases()}

    tot = collections.defaultdict(collections.Counter)
    n = collections.Counter()
    fails = collections.defaultdict(list)
    lengths = collections.defaultdict(list)
    for f in sorted(pdir.glob("*/*/run*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        if r.get("error") or r["case_id"] not in cases:
            continue
        obj = parse(r["raw"])[1]
        if not isinstance(obj, dict) or not isinstance(obj.get("companies"), list):
            continue
        for e in obj["companies"]:
            if not isinstance(e, dict):
                continue
            res = audit(e, cases[r["case_id"]])
            m = r["model"]
            n[m] += 1
            lengths[m].append(len((e.get("evidence") or "").split()))
            for k, ok in res.items():
                tot[m][k] += ok
            tot[m]["sufficient"] += all(res.values())
            for k, ok in res.items():
                if not ok:
                    fails[k].append((m, r["case_id"], r["run"], e.get("name"), e.get("round"), e.get("amount_usd"), e.get("evidence")))

    keys = ["E1 verbatim", "E2 short", "E3 round", "E4 amount", "E5 attributed", "E6 clean", "sufficient"]
    out = [f"# Evidence audit: prompt `{pdir.name}`\n",
           "Brief: *\"short quote from the article supporting the round and amount\"*. One row per model; "
           "% of extracted company entries passing each check. See the docstring in `evidence_audit.py` for definitions.\n",
           "| Model | Entries | Median words | " + " | ".join(keys) + " |", "|---|---|---|" + "---|" * len(keys)]
    for m in sorted(n):
        ls = sorted(lengths[m])
        out.append(f"| {m} | {n[m]} | {ls[len(ls)//2]} | " + " | ".join(f"{100*tot[m][k]/n[m]:.0f}%" for k in keys) + " |")
    for k in keys[:-1]:
        out += [f"\n## {k}: {len(fails[k])} failing entries\n"]
        if fails[k]:
            out += ["| Model | Case | Run | Company | Round | Amount | Evidence |", "|---|---|---|---|---|---|---|"]
            for m, cid, run, nm, rd, am, ev in fails[k]:
                out.append(f"| {m.split('/')[-1]} | {cid} | {run} | {nm} | {rd} | {am} | {json.dumps(ev, ensure_ascii=False)} |")
    res_dir = ROOT / "results" / pdir.name
    res_dir.mkdir(parents=True, exist_ok=True)
    (res_dir / "evidence.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:4 + len(n)]))
    print("\nfailing entries per check:", {k: len(fails[k]) for k in keys[:-1]})
    print(f"Wrote results/{pdir.name}/evidence.md")


if __name__ == "__main__":
    main()
