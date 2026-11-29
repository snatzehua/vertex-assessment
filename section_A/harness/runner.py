"""Run the Section A prompt against a suite of models and save every raw output.

Usage (from section_A/harness/):
    python3 runner.py                          # all models x all cases x 3 runs
    python3 runner.py --models anthropic/claude-haiku-5.5 --cases "S*"
    python3 runner.py --dry-run --cases F5.3*  # print the rendered prompt, no API call
    python3 runner.py --models mock            # offline pipeline check (echoes expected answers)

Raw outputs go to runs/<prompt_hash>/<model>/<case_id>/run<N>.json and are never modified.
Existing runs are skipped, so the command is resumable; use --force to redo them.
Keys come from the environment or ../.env (gitignored). Routing follows models.json "route_priority":
  ANTHROPIC_API_KEY   -> Claude models, direct (official SDK: pip install -r ../requirements.txt)
  OPENAI_API_KEY      -> GPT models, direct (OpenAI Chat Completions API)
  OPENROUTER_API_KEY  -> any model, via OpenRouter (fallback)
Any other OpenAI-compatible endpoint can be added as a "providers" entry in models.json.
Models with no usable key are skipped with a message. Run with ../.venv/bin/python if the SDK lives there.
"""
import argparse
import concurrent.futures as cf
import fnmatch
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent        # section_A/harness: code + models.json
ROOT = HERE.parent                            # section_A: prompt, test_cases/, runs/, results/
REPO = ROOT.parent                            # repo root: .env


def load_prompt():
    md = (ROOT / "prompt.md").read_text(encoding="utf-8")

    def block(heading):
        m = re.search(rf"^## {re.escape(heading)}\s*\n+```[a-z]*\n(.*?)\n```", md, re.S | re.M)
        if not m:
            sys.exit(f"prompt.md: no fenced block under '## {heading}'")
        return m.group(1)

    system, user = block("System message"), block("User template")
    if user.count("{article}") != 1:
        sys.exit("prompt.md: user template must contain {article} exactly once")
    sha = hashlib.sha256((system + "\x00" + user).encode()).hexdigest()[:8]
    return system, user, sha


def load_cases():
    req = json.loads((ROOT / "test_cases" / "test_inputs.json").read_text(encoding="utf-8"))["inputs"]
    dev = json.loads((ROOT / "test_cases" / "failure_cases.json").read_text(encoding="utf-8"))["cases"]
    return req + dev


def load_api_key(env_name):
    key = os.environ.get(env_name)
    env_file = REPO / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.strip().startswith(env_name + "="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def call_chat_completions(prov, key, model_id, system, user, temperature=None, price_per_mtok=None):
    """Any OpenAI-compatible endpoint (OpenAI, OpenRouter, Groq, local vLLM/Ollama...), configured in models.json."""
    body = {
        "model": model_id,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        prov.get("max_tokens_field", "max_tokens"): prov.get("max_tokens", 2000),
        **prov.get("extra_body", {}),
    }
    if temperature is not None:
        body["temperature"] = temperature
    req = urllib.request.Request(
        prov["base_url"].rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 **prov.get("extra_headers", {})},
    )
    delay = 2
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.loads(r.read())
            if "error" in data:
                raise RuntimeError(json.dumps(data["error"])[:300])
            msg = data["choices"][0]["message"]
            usage = data.get("usage") or {}
            if usage.get("cost") is None and price_per_mtok and usage.get("prompt_tokens") is not None:
                usage["cost"] = (usage["prompt_tokens"] * price_per_mtok["input"]
                                 + usage.get("completion_tokens", 0) * price_per_mtok["output"]) / 1e6
                usage["cost_is_estimate"] = True
            return {"raw": msg.get("content") or "", "usage": usage, "served_model": data.get("model"),
                    "provider": data.get("provider"), "finish_reason": data["choices"][0].get("finish_reason")}
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300]
            if e.code in (429, 500, 502, 503, 504) and attempt < 4:
                time.sleep(delay); delay *= 2; continue
            raise RuntimeError(f"HTTP {e.code}: {detail}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < 4:
                time.sleep(delay); delay *= 2; continue
            raise RuntimeError(f"network: {e}")


def mock_answer(case):
    """Return the expected answer with a verbatim evidence quote. Checks the pipeline end to end offline."""
    from score import evidence_supports  # lazy: score imports runner
    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n+", case["text"].strip()) if s.strip()]
    out = {"companies": []}
    for c in case["expected"]["companies"]:
        words = case["text"].split()
        windows = [" ".join(words[i:i + w]) for w in range(5, 31) for i in range(len(words) - w + 1)]
        pick = next((s for s in sents if c["name"] in s and len(s.split()) <= 30
                     and not evidence_supports({**c, "evidence": s})), None) or next(
            (s for s in windows if not evidence_supports({**c, "evidence": s})), sents[0])
        out["companies"].append({**c, "evidence": " ".join(pick.split()[:30])})
    return {"raw": json.dumps(out, ensure_ascii=False), "usage": None, "provider": "mock", "finish_reason": "stop"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", help="model ids (default: all in models.json); 'mock' for offline")
    ap.add_argument("--cases", nargs="*", default=["*"], help="case-id globs, e.g. 'S*' 'F5*'")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = json.loads((HERE / "models.json").read_text())
    system, user_tpl, sha = load_prompt()
    cases = [c for c in load_cases() if any(fnmatch.fnmatch(c["id"], g) for g in args.cases)]
    models = args.models or [m["id"] for m in cfg["models"]]
    if not cases:
        sys.exit("no cases matched")

    if args.dry_run:
        for c in cases:
            print(f"===== {c['id']} (prompt {sha}) =====\n[SYSTEM]\n{system}\n\n[USER]\n{user_tpl.replace('{article}', c['text'])}\n")
        return

    # Route each model to the first provider in route_priority that has a key and an ID for it.
    provs = cfg["providers"]
    keys = {name: load_api_key(p["key_env"]) for name, p in provs.items()}
    meta = {m["id"]: m for m in cfg["models"]}
    routes = {}
    for m in models:
        if m == "mock":
            routes[m] = "mock"
            continue
        spec = meta.get(m, {"id": m})  # an unlisted id can still go to providers keyed on "id"
        for name in cfg["route_priority"]:
            if keys.get(name) and spec.get(provs[name]["id_field"]):
                routes[m] = name
                break
        else:
            need = [provs[n]["key_env"] for n in cfg["route_priority"] if spec.get(provs[n]["id_field"])]
            print(f"  SKIP {m}: no key for it (needs one of {', '.join(need)})")
    models = [m for m in models if m in routes]
    if not models:
        sys.exit("No model has a usable API key. See .env.example.")
    for m in models:
        print(f"  route {m} -> {routes[m]}")
    if "anthropic" in routes.values():
        from anthropic_direct import call_anthropic  # needs the SDK: pip install -r requirements.txt

    def call(m, system, user):
        name = routes[m]
        prov, spec = provs[name], meta.get(m, {"id": m})
        model_id = spec[prov["id_field"]]
        price = spec.get(f"{name}_price_per_mtok")
        if prov["kind"] == "anthropic_sdk":
            return call_anthropic(keys[name], model_id, system, user, prov.get("max_tokens", 16000), price)
        if spec.get("max_tokens"):  # per-model override, e.g. reasoning models that need headroom
            prov = {**prov, "max_tokens": spec["max_tokens"]}
        return call_chat_completions(prov, keys[name], model_id, system, user,
                                     cfg["defaults"].get("temperature"), price)

    out_root = ROOT / "runs" / sha
    jobs = []
    for m in models:
        for c in cases:
            for n in range(1, args.runs + 1):
                path = out_root / m.replace("/", "__") / c["id"] / f"run{n}.json"
                if path.exists() and not args.force:
                    try:
                        if not json.loads(path.read_text()).get("error"):
                            continue  # keep successful runs; retry errored ones
                    except json.JSONDecodeError:
                        pass
                jobs.append((m, c, n, path))
    print(f"prompt {sha}: {len(jobs)} calls to make ({len(models)} models x {len(cases)} cases x {args.runs} runs, minus cached)")

    def work(job):
        m, c, n, path = job
        user = user_tpl.replace("{article}", c["text"])
        t0 = time.time()
        rec = {"model": m, "case_id": c["id"], "run": n, "prompt_sha": sha, "route": routes[m],
               "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        try:
            res = mock_answer(c) if m == "mock" else call(m, system, user)
            rec.update(res, error=None)
        except Exception as e:  # recorded, never hidden
            rec.update(raw=None, error=str(e))
        rec["latency_s"] = round(time.time() - t0, 2)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        return rec

    done = errors = 0
    with cf.ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        for rec in ex.map(work, jobs):
            done += 1
            if rec["error"]:
                errors += 1
                print(f"  ERROR {rec['model']} {rec['case_id']} run{rec['run']}: {rec['error'][:120]}")
            if done % 25 == 0 or done == len(jobs):
                print(f"  {done}/{len(jobs)} done ({errors} errors)")
    (out_root / "prompt_snapshot.md").write_text(f"# Prompt {sha}\n\n## System\n\n{system}\n\n## User template\n\n{user_tpl}\n", encoding="utf-8")
    print(f"Raw outputs in runs/{sha}/. Next: python3 score.py --prompt {sha}")


if __name__ == "__main__":
    main()
