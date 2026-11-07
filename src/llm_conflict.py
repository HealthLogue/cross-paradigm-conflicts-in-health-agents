"""Question-aware LLM conflict detector (`conflict.detector: llm`).

Table 1r showed why a pairwise detector fails here: a cross-paradigm
disagreement is usually relative to the question ("for this, A recommends X,
B recommends not-X"), and a model that never sees the question fires on
off-topic sentence pairs instead. This one gets the question plus each
paradigm's position chunk, via `prompts/conflict_check.txt` (kept out of
code so prompt edits stay clean diffs -- docs/PROMPTS.md). The current
prompt (v3, Table 1t) uses the eval set's three disagreement types; v1, the
kit prompt ("incompatible actions" only), is Table 1s.

Billed and NOT validated by default: hand-check its `reason` strings on the
dev split (`src/validate_conflict_detector.py --detectors llm`) before any
number from it is reported.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .llm_clients import BudgetTracker, call_anthropic, call_openai
from .llm_judge import JUDGE_MODELS

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "conflict_check.txt"
_STANCES = {"supports", "opposes", "neutral"}
_CONFLICT_TYPES = {"recommendation_conflicts", "evidence_level_gap", "mechanism_differs"}
_PROMPT: str | None = None
# Same prompt -> same judgment: sweeps and policy runs re-judge identical
# position sets many times, and re-billing them adds cost but no information.
_CACHE: dict[str, dict] = {}
_CACHE_FILE: Path | None = None
# 400 truncated real replies on the test set (the judge sometimes adds a
# per-position "detail" field), which then read as judge errors.
_MAX_TOKENS = 1024


def use_disk_cache(path: str | Path) -> None:
    """Share judgments across runs (JSONL, append-only). The judge is
    temperature-0 and keyed on the full prompt, so a hit is the same input;
    it also keeps the detector fixed across seeds, so seed variance is the
    generator's alone."""
    global _CACHE_FILE
    _CACHE_FILE = Path(path)
    _CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if _CACHE_FILE.exists():
        for line in _CACHE_FILE.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue  # a line cut short by a kill or a concurrent writer
            _CACHE[row["key"]] = row["judgment"]


def _prompt() -> str:
    global _PROMPT
    if _PROMPT is None:
        _PROMPT = PROMPT_PATH.read_text(encoding="utf-8")
    return _PROMPT


def format_sources(positions) -> str:
    blocks = []
    for p in positions:
        if p.sources:
            blocks.append("\n\n".join(
                f"[{p.paradigm}] chunk_id={cid} evidence_level={level}\n{text}"
                for cid, level, text in p.sources))
            continue
        shown_id = p.snippet_chunk_id or (p.chunk_ids[0] if p.chunk_ids else "")
        blocks.append(f"[{p.paradigm}] chunk_id={shown_id} "
                      f"evidence_level={p.evidence_level}\n{p.snippet}")
    return "\n\n".join(blocks)


def _call(prompt: str, provider: str, budget: BudgetTracker | None) -> str:
    model = JUDGE_MODELS[provider]
    if provider == "openai":
        return call_openai(prompt, model, max_tokens=_MAX_TOKENS, budget=budget)
    if provider == "anthropic":
        return call_anthropic(prompt, model, max_tokens=_MAX_TOKENS, budget=budget)
    raise ValueError(f"Unknown provider for the llm conflict detector: {provider!r}")


def parse_judgment(text: str, paradigms: list[str]) -> dict:
    """{"is_discordant": bool, "stances": {paradigm: stance}, "conflict_type": str,
    "reason": str}.

    Paradigms the judge leaves out read as neutral; anything that is not
    JSON with a boolean is_discordant raises, so a formatting slip is never
    silently scored as "no conflict".
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"Conflict judge did not return JSON: {text!r}")
    parsed = json.loads(match.group(0))
    if not isinstance(parsed.get("is_discordant"), bool):
        raise ValueError(f"Conflict judge gave no boolean is_discordant: {text!r}")
    stances = {p: "neutral" for p in paradigms}
    positions = parsed.get("positions", []) or []
    if not isinstance(positions, list) or not all(isinstance(p, dict) for p in positions):
        raise ValueError(f"Conflict judge gave malformed positions: {text!r}")
    for pos in positions:
        paradigm = str(pos.get("paradigm", "")).strip().lower()
        stance = str(pos.get("stance", "")).strip().lower()
        if paradigm in stances and stance in _STANCES:
            stances[paradigm] = stance
    conflict_type = str(parsed.get("conflict_type", "")).strip().lower()
    return {"is_discordant": parsed["is_discordant"], "stances": stances,
            "conflict_type": conflict_type if conflict_type in _CONFLICT_TYPES else "",
            "reason": str(parsed.get("reason", ""))}


def judge_conflict(question: str, positions, provider: str,
                   budget: BudgetTracker | None = None, max_retries: int = 1) -> dict:
    prompt = (_prompt().replace("{question}", question)
              .replace("{sources}", format_sources(positions)))
    paradigms = [p.paradigm for p in positions]
    key = f"{provider}:{JUDGE_MODELS.get(provider, '')}\n{prompt}"
    if key in _CACHE:
        return _CACHE[key]
    for attempt in range(max_retries + 1):
        text = _call(prompt, provider, budget)
        try:
            _CACHE[key] = parse_judgment(text, paradigms)
            if _CACHE_FILE is not None:
                with _CACHE_FILE.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"key": key, "judgment": _CACHE[key]}) + "\n")
            return _CACHE[key]
        except (ValueError, TypeError, json.JSONDecodeError):
            if attempt == max_retries:
                raise
    raise AssertionError("unreachable")
