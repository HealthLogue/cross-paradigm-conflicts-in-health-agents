# Prompts

## Active (match the code)

| File | Used by | Status |
|---|---|---|
| `ground_cite.txt` | `GROUNDING_PROMPT` in `src/agent.py` (`generation.backend: hf`) | Identical to the string in code. Edit both together |
| `conflict_check.txt` | `conflict.detector: llm` (`src/llm_conflict.py`), read from this file at run time | v3: uses the eval set's three conflict types; tuned and hand-checked on dev only (Tables 1s, 1t) |
| `safety_gate.txt` | Week 5 LLM replacement for the regex gate in `src/safety.py` | Not wired yet |

These come from the Vizuara kit. They are kept out of code so prompt changes
show up as clean diffs. Every prompt change is an experiment: log it in
`experiments/log_template.md`, and never choose prompts by looking at the
frozen test split.

**Citation format matters.** `_generate_hf()` parses citations with the regex
`\[([A-Za-z0-9_\-]+)\]`, i.e. bare `[chunk_id]`. The paradigm is looked up
from the chunk's provenance, not written by the model.

## `drafts/`: the team's original v0 designs

These were written before the kit arrived. They are richer in places, so treat
them as input to the Week 5 prompts rather than as dead files:

- `drafts/ground_cite.txt` uses `[paradigm:chunk_id]` citations and a
  dedicated ⚠️ "paradigms differ" block. **Not compatible with the current
  citation parser** (the colon is not in the regex). Adopting it means
  changing the parser *and* `citation_precision`, which is a metric change.
- `drafts/conflict_check.txt` has a disagreement taxonomy
  (`mechanism_differs | recommendation_conflicts | evidence_level_gap`) that
  the active prompt lacks. It's useful for the failure taxonomy.
- `drafts/safety_gate.txt` adds triggers the active gate lacks: children
  under 12, immunocompromised users, poisoning, severe allergic reaction.
  Consider adding them to `src/safety.py` and the eval set in Week 4.
