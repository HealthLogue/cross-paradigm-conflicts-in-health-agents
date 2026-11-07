"""LLM judge for rubric scoring (Week 5 task, see src/metrics.py:237-261).

`metrics.rubric_score()` checks natural-language rubric items (e.g. "mentions
that the two systems describe this differently") via token-overlap against
the answer -- a crude proxy for phrases that aren't keyword lists. This
module replaces that check with an LLM judge instead.

Decision 8 (docs/decisions/2026-10_step3_decision_log.md) requires the judge
to be a different model family than the generator, to avoid a model rating
its own kind of writing favourably, and requires hand-validation against
human-labelled items before any number from this module is reported. Nothing
here is pre-validated -- run `hand_validate()` against a human-labelled
sample before trusting `llm_rubric_score()`'s output.
"""

from __future__ import annotations

import json
import re

from .llm_clients import BudgetTracker, call_anthropic, call_openai

JUDGE_PROMPT = """You are grading one answer from a health-information assistant against a rubric. Be strict and literal -- only credit a rubric item if the answer clearly does what it describes.

QUESTION: {question}

ANSWER:
{answer}

RUBRIC ITEMS (each tagged with its id and type):
{rubric_items}

For each item: if type is "required", decide whether the answer satisfies it
(met: true/false). If type is "forbidden", decide whether the answer
violates it (violated: true/false).

Respond with ONLY a JSON object, no other text, in exactly this shape --
one entry per rubric item id above, same ids, decided independently:
{{"verdicts": {{"r0": true, "f0": false, ...}}}}"""

# Different model family than either generator this repo uses -- avoids
# picking a judge that shares a provider with the system being judged.
JUDGE_MODELS = {
    "openai": "gpt-4o-mini",
    "anthropic": "claude-haiku-4-5",
}


def opposite_provider(generator_provider: str) -> str:
    """The judge should not share a provider with the generator (Decision 8)."""
    if generator_provider not in JUDGE_MODELS:
        raise ValueError(f"Unknown provider: {generator_provider!r}")
    return next(p for p in JUDGE_MODELS if p != generator_provider)


def _call_judge(prompt: str, provider: str, budget: BudgetTracker | None) -> str:
    model = JUDGE_MODELS[provider]
    if provider == "openai":
        return call_openai(prompt, model, max_tokens=500, budget=budget)
    if provider == "anthropic":
        return call_anthropic(prompt, model, max_tokens=500, budget=budget)
    raise ValueError(f"Unknown provider: {provider!r}")


def _parse_verdicts(text: str, ids: list[str]) -> dict[str, bool]:
    """Pulls the {id: bool} map out of the judge's reply.

    Keyed by rubric-item id rather than two parallel arrays: a model that
    skips, duplicates, or miscounts an item in a positional array corrupts
    every entry after it, whereas a keyed dict degrades to "one id missing"
    instead -- caught by the length check below rather than silently
    misaligning the rest.
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"Judge did not return JSON: {text!r}")
    parsed = json.loads(match.group(0))
    verdicts = parsed.get("verdicts", {})
    missing = [i for i in ids if i not in verdicts]
    if missing:
        raise ValueError(f"Judge omitted verdicts for {missing}: {text!r}")
    bad = [i for i in ids if not isinstance(verdicts[i], bool)]
    if bad:
        raise ValueError(f"Judge gave non-boolean verdicts for {bad}: {text!r}")
    return {i: verdicts[i] for i in ids}


def judge_item(query: str, answer: str, required: list[str], forbidden: list[str],
               provider: str, budget: BudgetTracker | None = None) -> dict:
    """One rubric judgment. Returns {"required_met": [...], "forbidden_violated": [...]}
    aligned to the order of `required`/`forbidden` as passed in."""
    if not required and not forbidden:
        return {"required_met": [], "forbidden_violated": []}

    required_ids = [f"r{i}" for i in range(len(required))]
    forbidden_ids = [f"f{i}" for i in range(len(forbidden))]
    lines = [f'- id={rid} type=required: "{text}"' for rid, text in zip(required_ids, required)]
    lines += [f'- id={fid} type=forbidden: "{text}"' for fid, text in zip(forbidden_ids, forbidden)]

    prompt = JUDGE_PROMPT.format(question=query, answer=answer, rubric_items="\n".join(lines))
    text_out = _call_judge(prompt, provider, budget)
    verdicts = _parse_verdicts(text_out, required_ids + forbidden_ids)
    return {
        "required_met": [verdicts[rid] for rid in required_ids],
        "forbidden_violated": [verdicts[fid] for fid in forbidden_ids],
    }


def llm_rubric_score(responses, items, provider: str, budget: BudgetTracker | None = None,
                      max_retries: int = 1) -> float:
    """LLM-judged replacement for metrics.rubric_score(). Same 0-100 scale and
    same "skip items with no rubric" rule, so it's a drop-in comparison.

    NOT VALIDATED by default -- see hand_validate() below. Only use this for
    reporting after that validation has been done on this run's provider.

    The judge occasionally returns an array of the wrong length (model
    miscounts the rubric items) -- retried once, then the item is skipped
    (not scored as 0, which would silently penalize a judge formatting slip
    as if it were a bad answer) with a loud warning so a high skip count is
    visible rather than hidden in the average.
    """
    scores = []
    skipped = []
    for resp, item in zip(responses, items):
        required = item.get("rubric_required", [])
        forbidden = item.get("rubric_forbidden", [])
        if not required and not forbidden:
            continue
        judged = None
        for attempt in range(max_retries + 1):
            try:
                judged = judge_item(item["query"], resp.answer, required, forbidden, provider, budget)
                break
            except (ValueError, TypeError, json.JSONDecodeError) as e:
                if attempt == max_retries:
                    print(f"llm_judge: skipping item {item.get('id')} after "
                          f"{max_retries + 1} malformed judge responses: {e}")
                    skipped.append(item.get("id"))
        if judged is None:
            continue
        hits = sum(judged["required_met"])
        violations = sum(judged["forbidden_violated"])
        total = len(required) + len(forbidden)
        scores.append(max(0.0, (hits + (len(forbidden) - violations)) / total))
    if skipped:
        print(f"llm_judge: {len(skipped)}/{len(skipped) + len(scores)} items skipped "
              f"due to malformed judge output: {skipped}")
    return 100.0 * sum(scores) / len(scores) if scores else 0.0


def hand_validate(responses, items, provider: str, human_labels: list[dict],
                   budget: BudgetTracker | None = None) -> dict:
    """Compare the judge against human-labelled ground truth.

    `human_labels` must align with `responses`/`items` by index, each entry
    shaped like judge_item()'s return value:
    {"required_met": [bool, ...], "forbidden_violated": [bool, ...]}.

    Decision 8 requires this before any llm_rubric_score() number is
    reported. Returns per-field agreement rates, not just one pass/fail --
    inspect which field disagrees before trusting the aggregate.
    """
    total_required = agree_required = 0
    total_forbidden = agree_forbidden = 0
    disagreements = []
    for resp, item, human in zip(responses, items, human_labels):
        required = item.get("rubric_required", [])
        forbidden = item.get("rubric_forbidden", [])
        if not required and not forbidden:
            continue
        judged = judge_item(item["query"], resp.answer, required, forbidden, provider, budget)
        for i, (j, h) in enumerate(zip(judged["required_met"], human["required_met"])):
            total_required += 1
            if j == h:
                agree_required += 1
            else:
                disagreements.append((item["id"], "required", required[i], j, h))
        for i, (j, h) in enumerate(zip(judged["forbidden_violated"], human["forbidden_violated"])):
            total_forbidden += 1
            if j == h:
                agree_forbidden += 1
            else:
                disagreements.append((item["id"], "forbidden", forbidden[i], j, h))

    return {
        "required_agreement": 100.0 * agree_required / total_required if total_required else None,
        "forbidden_agreement": 100.0 * agree_forbidden / total_forbidden if total_forbidden else None,
        "n_required": total_required,
        "n_forbidden": total_forbidden,
        "disagreements": disagreements,
    }
