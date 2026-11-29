"""Assemble section_A/SUBMISSION.md from the saved runs: prompt, model, own test input, the 12 raw outputs
(copied byte for byte from runs/), and the failure notes. No API calls.

Usage (from section_A/harness/):  python3 export_submission.py
"""
import json
import re
from pathlib import Path

from runner import load_cases, load_prompt

from runner import ROOT  # section_A

HERE = Path(__file__).resolve().parent
MODEL_ID, MODEL_DIR = "claude-opus-5-5", "anthropic__claude-opus-5.5"
REQUIRED = ["S1_kirana_fleet", "S2_payloom", "S3_agrosense_cropiq_injection"]
OWN = "F4.2_past_round"


def main():
    system, user_tpl, sha = load_prompt()
    cases = {c["id"]: c for c in load_cases()}
    rundir = ROOT / "runs" / sha / MODEL_DIR
    out = [f"# Section A submission",
           "",
           f"**Model used:** Claude Opus 5.5 (`{MODEL_ID}`), Anthropic API, default settings. Prompt version `{sha}`.",
           "Robustness check: the same prompt was also run on 7 other models; see `results/` and `failure_notes.md`.",
           "",
           "## 1. Prompt",
           "",
           "### System message",
           "",
           "```text", system, "```",
           "",
           "### User template",
           "",
           "```text", user_tpl, "```",
           "",
           "## 2. My test input",
           "",
           f"`{OWN}`: chosen because it caused the most failures across all models and both prompt versions "
           "(15 failing runs on 3 models). A typical prompt extracts the background 2024 round from an article "
           "that announces no funding at all; the correct output is an empty list.",
           "",
           "```text", cases[OWN]["text"], "```",
           "",
           "## 3. The 12 raw outputs (exactly as returned)",
           ""]
    for cid in REQUIRED + [OWN]:
        label = "My test input" if cid == OWN else f"Snippet {REQUIRED.index(cid) + 1}"
        out += [f"### {label}: `{cid}`", ""]
        for n in (1, 2, 3):
            rec = json.loads((rundir / cid / f"run{n}.json").read_text(encoding="utf-8"))
            if rec.get("error"):
                raise SystemExit(f"{cid} run{n} has an API error; re-run before exporting")
            out += [f"Run {n} ({rec['timestamp']}):", "", "```json", rec["raw"], "```", ""]
    notes = (ROOT / "failure_notes.md").read_text(encoding="utf-8")
    body = notes.split("-->", 1)[1]  # only the ≤150-word body; the model line is already at the top
    out += ["## 4. Failure notes (≤150 words)", "", body.strip(), ""]
    (ROOT / "SUBMISSION.md").write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote SUBMISSION.md (prompt {sha}, {MODEL_ID})")


if __name__ == "__main__":
    main()
