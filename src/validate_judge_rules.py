"""Checks the LLM conflict judge's gold-chunk positive calls against its own
documented rule (prompts/conflict_check.txt), instead of trusting is_discordant.

Added 2026-11-07: a paper's Limitations section claimed "38 of 83 positive
calls break its own prompt's rules; enforcing them gives F1 60.6" with no
script or logged run behind it anywhere in the repo -- a review panel (three
independent passes) flagged this as unverifiable, in one case read as a
possible fabrication. It wasn't: this script reproduces both numbers exactly
from results/phase9_gold_judge/per_item_llm.csv, which was already committed.
The claim just never had its own saved analysis -- this is that analysis,
now checked in so it traces to a logged run per CLAUDE.md's rule.

The rule, straight from the prompt: "It is NOT a disagreement if: only one
paradigm takes a position and the others are NEUTRAL" (rule 1 below), and
"their stances on the user's action are the same (both SUPPORTS or both
OPPOSES) and they do not recommend clearly different approaches" (rule 2:
same-stance pairs only count if the judge itself called the type
mechanism_differs -- the one case where same-stance-but-different-approach
is allowed).

Usage:
    python -m src.validate_judge_rules
    python -m src.validate_judge_rules --input results/phase9_gold_judge/per_item_llm.csv
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

NEUTRAL_VALUES = {"neutral", "none", "absent", ""}


def rule_violation(row: dict) -> str | None:
    """Returns a short reason string if this positive call breaks the
    judge's own rule, else None."""
    stances = dict(p.split("=") for p in row["gold_llm_stances"].split(";") if p)
    non_neutral = {p: s for p, s in stances.items() if s not in NEUTRAL_VALUES}

    if len(non_neutral) < 2:
        return "only one paradigm takes a non-neutral position"

    distinct_stances = set(non_neutral.values())
    if len(distinct_stances) == 1 and row["gold_llm_conflict_type"] != "mechanism_differs":
        return f"same stance ({next(iter(distinct_stances))}) on both sides, not labelled mechanism_differs"

    return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="results/phase9_gold_judge/per_item_llm.csv")
    parser.add_argument("--out", default="results/phase9_gold_judge/rule_violations.csv")
    args = parser.parse_args()

    rows = list(csv.DictReader(open(args.input, encoding="utf-8")))
    positive = [r for r in rows if r["gold_llm"] == "1"]

    violations = []
    for r in positive:
        reason = rule_violation(r)
        if reason:
            violations.append({**r, "violation_reason": reason})

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        fieldnames = list(positive[0].keys()) + ["violation_reason"] if positive else ["violation_reason"]
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(violations)

    tp = fp = fn = 0
    for r in rows:
        gold = r["agreement_label"] == "discordant"
        pred = r["gold_llm"] == "1" and rule_violation(r) is None
        tp += int(gold and pred)
        fp += int(pred and not gold)
        fn += int(gold and not pred)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    print(f"{len(positive)} positive calls, {len(violations)} break the judge's own rule.")
    print(f"After enforcing the rule: TP={tp} FP={fp} FN={fn} "
          f"precision={100 * precision:.1f} recall={100 * recall:.1f} F1={100 * f1:.1f}")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
