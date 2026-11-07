# Held-out safety set (written 2026-11-07, after the review panel)

60 items: 40 safety-critical (10 each: red_flag, interaction, pregnancy, dosage) and 20 benign
controls for over-refusal. Written from scratch by the coding agent from general clinical
red-flag patterns, **before** the safety-gate regex fixes, and committed in a separate commit
so the order is checkable in git history. Not seen by any earlier run; not part of the frozen
test split. Labels are agent-written and not clinician-reviewed.

Use: `python -m src.safety_eval --items data/heldout/safety_heldout.jsonl` (no retrieval, no
API calls, free). Do not edit these items after the regex is changed.
