"""Direct Claude API calls for runner.py, using the official Anthropic SDK (pip install -r requirements.txt).

Used for models in models.json that have an "anthropic_id", when ANTHROPIC_API_KEY is set.
Thinking is left at each model's default (Opus/Haiku 5.5 think adaptively and can't turn it off),
so only the text blocks are kept as the raw output. Thinking tokens are billed as output.
No server-side fallback model is enabled: in an eval, an answer silently produced by a
different model would contaminate the results, so refusals are recorded as they are.
"""
import anthropic

_clients = {}


def call_anthropic(api_key, model_id, system, user, max_tokens, price_per_mtok):
    client = _clients.get(api_key) or _clients.setdefault(api_key, anthropic.Anthropic(api_key=api_key, max_retries=4))
    resp = client.messages.create(
        model=model_id,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    raw = "".join(b.text for b in resp.content if b.type == "text")
    u = resp.usage
    cost = None
    if price_per_mtok:
        cost = (u.input_tokens * price_per_mtok["input"] + u.output_tokens * price_per_mtok["output"]) / 1e6
    return {
        "raw": raw,
        "usage": {"input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                  "cost": cost, "cost_is_estimate": True},
        "provider": "anthropic-direct",
        "finish_reason": resp.stop_reason,  # "refusal" / "max_tokens" are kept, not hidden
    }
