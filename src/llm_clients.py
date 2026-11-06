"""Thin API clients for the "api" generation backend (src/agent.py).

Added when local `hf` generation (configs/default.yaml Week 5 plan,
Qwen2.5-7B-Instruct in bf16) turned out to not fit in memory on the dev
machine. OPENAI_API_KEY / ANTHROPIC_API_KEY (real, billed credentials) take
over the role `hf` was meant to play. No Qwen/third-party provider here --
see docs/decisions/2026-10_step3_decision_log.md Decision 7.

Deliberately stdlib-only (urllib), matching this repo's "no deps casually"
rule -- pulling in the `openai`/`anthropic` SDKs for two JSON POSTs isn't
worth a new dependency.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

# $ per 1M tokens, (input, output). Verified against provider pricing pages
# 2026-11-03 -- re-check before trusting budget math if it's been a while.
PRICING: dict[str, dict[str, tuple[float, float]]] = {
    "openai": {
        "gpt-4o-mini": (0.15, 0.60),
    },
    "anthropic": {
        "claude-haiku-4-5": (1.00, 5.00),
    },
}

_ENV_LOADED = False


def _load_env_file() -> None:
    """Populate os.environ from cross-paradigm/.env, without a dotenv dep.

    Only fills keys that aren't already set, so an explicitly exported env
    var still wins over the file.
    """
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    _ENV_LOADED = True

    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


class BudgetExceeded(RuntimeError):
    """Raised when a call would push cumulative spend past the hard cap."""


class BudgetTracker:
    """Tracks real, usage-based spend for one eval run and hard-stops it.

    Costed off each response's actual token usage (not an estimate), since
    real money is on the line (see 2026-11-03 constraint: ~$20 total across
    OpenAI + Anthropic for this eval pass). Checked before AND after every
    call: before, so a call already known to blow the budget never fires;
    after, so the actual usage (which can exceed what max_tokens implied)
    is still caught.
    """

    def __init__(self, limit_usd: float):
        self.limit_usd = limit_usd
        self.spent_usd = 0.0
        self.calls = 0

    def check(self, estimated_cost_usd: float) -> None:
        if self.spent_usd + estimated_cost_usd > self.limit_usd:
            raise BudgetExceeded(
                f"Budget exceeded: ${self.spent_usd:.4f} spent, "
                f"${self.limit_usd:.2f} limit, next call est. "
                f"${estimated_cost_usd:.4f}."
            )

    def record(self, cost_usd: float) -> None:
        self.spent_usd += cost_usd
        self.calls += 1
        if self.spent_usd > self.limit_usd:
            raise BudgetExceeded(
                f"Budget exceeded after actual usage: ${self.spent_usd:.4f} "
                f"spent against a ${self.limit_usd:.2f} limit."
            )


def _cost_usd(provider: str, model: str, input_tokens: int, output_tokens: int) -> float:
    in_rate, out_rate = PRICING[provider][model]
    return (input_tokens / 1_000_000) * in_rate + (output_tokens / 1_000_000) * out_rate


def _rough_input_tokens(prompt: str) -> int:
    """~4 chars/token, used only as a pre-call estimate for the budget gate."""
    return max(1, len(prompt) // 4)



_RETRY_CODES = {429, 500, 502, 503, 504, 529}


def _post_json(req: urllib.request.Request, name: str, attempts: int = 5) -> dict:
    """POST with backoff on rate-limit/overload/network errors only. Auth and
    request errors still fail at once, so a bad key never hides in retries."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code not in _RETRY_CODES or attempt == attempts - 1:
                raise RuntimeError(f"{name} API error {e.code}: "
                                   f"{e.read().decode('utf-8', 'replace')}") from e
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == attempts - 1:
                raise RuntimeError(f"{name} API unreachable: {e}") from e
        time.sleep(2 ** attempt * 2)
    raise AssertionError("unreachable")

def call_openai(prompt: str, model: str, max_tokens: int, budget: BudgetTracker | None) -> str:
    _load_env_file()
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set (checked env and .env).")

    if budget is not None:
        est_in = _rough_input_tokens(prompt)
        budget.check(_cost_usd("openai", model, est_in, max_tokens))

    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": 0,
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    payload = _post_json(req, "OpenAI")

    usage = payload.get("usage", {})
    if budget is not None:
        budget.record(_cost_usd(
            "openai", model,
            usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0),
        ))
    return payload["choices"][0]["message"]["content"]


def call_anthropic(prompt: str, model: str, max_tokens: int, budget: BudgetTracker | None) -> str:
    _load_env_file()
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set (checked env and .env).")

    if budget is not None:
        est_in = _rough_input_tokens(prompt)
        budget.check(_cost_usd("anthropic", model, est_in, max_tokens))

    body = json.dumps({
        "model": model,
        "max_tokens": max_tokens,
        "temperature": 0,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    payload = _post_json(req, "Anthropic")

    usage = payload.get("usage", {})
    if budget is not None:
        budget.record(_cost_usd(
            "anthropic", model,
            usage.get("input_tokens", 0), usage.get("output_tokens", 0),
        ))
    return "".join(block.get("text", "") for block in payload.get("content", []))
