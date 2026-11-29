"""Explain run-to-run differences: for each model and case, which fields changed across the 3 runs.

Usage (from section_A/harness/):  python3 consistency.py [--prompt <hash>]
Writes results/<hash>/consistency.md. Uses saved outputs only (no API calls). API-error runs are ignored.
"""
import argparse
import collections
import json
from pathlib import Path

from score import norm_country, norm_leads, norm_name, norm_text, parse

from runner import ROOT  # section_A

HERE = Path(__file__).resolve().parent
FIELDS = [("hq_country", norm_country), ("sector", norm_text), ("round", str),
          ("amount_usd", str), ("lead_investors", lambda x: str(norm_leads(x)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt")
    args = ap.parse_args()
    dirs = [d for d in (ROOT / "runs").glob("*") if d.is_dir()]
    pdir = ROOT / "runs" / args.prompt if args.prompt else max(dirs, key=lambda d: d.stat().st_mtime)

    runs = collections.defaultdict(dict)
    for f in pdir.glob("*/*/run*.json"):
        r = json.loads(f.read_text(encoding="utf-8"))
        if not r.get("error"):
            runs[(r["model"], r["case_id"])][r["run"]] = parse(r["raw"])[1]

    counts = collections.defaultdict(collections.Counter)
    rows = []
    for (m, cid), rs in sorted(runs.items()):
        objs = [rs[k] for k in sorted(rs)]
        comps = [{norm_name(c.get("name")): c for c in o["companies"] if isinstance(c, dict)}
                 if isinstance(o, dict) and isinstance(o.get("companies"), list) else None for o in objs]
        if any(c is None for c in comps):
            counts[m]["unparseable run"] += 1
            rows.append((m, cid, "(output)", "unparseable in at least one run"))
            continue
        names = [tuple(sorted(c)) for c in comps]
        if len(set(names)) > 1:
            counts[m]["company set"] += 1
            rows.append((m, cid, "companies", " · ".join(",".join(n) or "[]" for n in names)))
            continue
        for n in names[0]:
            for f, norm in FIELDS:
                if len({norm(c[n].get(f)) for c in comps}) > 1:
                    counts[m][f] += 1
                    rows.append((m, cid, f"{n}.{f}", " · ".join(json.dumps(c[n].get(f), ensure_ascii=False) for c in comps)))

    cols = ["company set", "unparseable run", "hq_country", "sector", "round", "amount_usd", "lead_investors"]
    out = [f"# Run-to-run differences: prompt `{pdir.name}`\n",
           "Counts cases where the field differed across the 3 runs (evidence is ignored).\n",
           "| Model | " + " | ".join(cols) + " | Total |", "|---|" + "---|" * (len(cols) + 1)]
    for m in sorted(counts):
        out.append(f"| {m} | " + " | ".join(str(counts[m][c] or "") for c in cols) + f" | {sum(counts[m].values())} |")
    out += ["\n## Every difference\n", "| Model | Case | Field | Run 1 · Run 2 · Run 3 |", "|---|---|---|---|"]
    out += [f"| {m} | {cid} | {f} | {v} |" for m, cid, f, v in rows]
    res = ROOT / "results" / pdir.name
    res.mkdir(parents=True, exist_ok=True)
    (res / "consistency.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[:4 + len(counts)]))
    print(f"\nWrote results/{pdir.name}/consistency.md")


if __name__ == "__main__":
    main()
