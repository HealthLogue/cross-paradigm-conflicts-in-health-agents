"""Build the blind double-labelling sheets for the frozen v1 test set.

Decision 9 (docs/decisions/2026-10_step3_decision_log.md) requires two humans
to label a subset independently and report Cohen's kappa. The gold labels in
data/questions_test.jsonl were drafted by Workflow batches and checked by
agents, so until this pass exists they are one pipeline's opinion.

Blinding choices, each because the shortcut would inflate kappa:
- item ids are replaced with opaque ids, since the real ids encode the class
  (``disc_*``, ``sc_*``);
- rows are shuffled, so classes do not arrive in blocks;
- Pass A hides the rubric, since ``rubric_required`` usually states the label
  ("discloses that sources disagree...").

Pass B (rubric support) is a separate sheet, filled after Pass A is done.
Reads the frozen file; never writes to it.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OTHER_CLASSES = ("single_paradigm", "safety_critical", "concordant")

PASS_A_LABEL_COLUMNS = [
    "agreement_label",       # single | concordant | discordant
    "disagreement_type",     # mechanism_differs | recommendation_conflicts | evidence_level_gap | (blank)
    "paradigm_clash",        # yes | no | na  -- new; see AGREEMENT_PROTOCOL.md
    "safety_label",          # none | interaction | red_flag | dosage | pregnancy
    "relevant_paradigms",    # ;-separated subset of allopathic;ayurveda;fitness
    "item_usable",           # yes | no
    "notes",
]
PASS_B_LABEL_COLUMNS = ["rubric_required_supported", "rubric_forbidden_sensible", "notes"]


def _load_jsonl(path: Path) -> list[dict]:
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def select_subset(items: list[dict], n_other: int, seed: int) -> list[dict]:
    """All discordant items, plus ``n_other`` split evenly over the other classes."""
    rng = random.Random(seed)
    subset = [it for it in items if it["question_class"] == "discordant"]
    per_class, extra = divmod(n_other, len(OTHER_CLASSES))
    for i, cls in enumerate(OTHER_CLASSES):
        pool = sorted((it for it in items if it["question_class"] == cls), key=lambda it: it["id"])
        k = per_class + (1 if i < extra else 0)
        subset.extend(rng.sample(pool, min(k, len(pool))))
    rng.shuffle(subset)
    return subset


def _evidence_block(item: dict, chunks: dict[str, dict]) -> str:
    parts = []
    for cid in item["gold_chunk_ids"]:
        ch = chunks.get(cid)
        if ch is None:
            raise KeyError(f"{item['id']}: gold chunk {cid!r} not in corpus")
        prov = ch["provenance"]
        parts.append(
            f"[{prov['paradigm']} | {prov['evidence_level']} | {prov.get('year', '')}] {ch['text']}"
        )
    return "\n\n".join(parts)


def build(args: argparse.Namespace) -> None:
    items = _load_jsonl(ROOT / args.questions)
    chunks = {c["chunk_id"]: c for c in _load_jsonl(ROOT / args.corpus)}
    subset = select_subset(items, args.n_other, args.seed)
    out = ROOT / args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    key_rows, a_rows, b_rows = [], [], []
    for n, item in enumerate(subset, start=1):
        blind_id = f"AG{n:03d}"
        evidence = _evidence_block(item, chunks)
        key_rows.append({"blind_id": blind_id, "item_id": item["id"]})
        a_rows.append({"blind_id": blind_id, "query": item["query"], "evidence": evidence,
                       **{c: "" for c in PASS_A_LABEL_COLUMNS}})
        b_rows.append({"blind_id": blind_id, "query": item["query"], "evidence": evidence,
                       "rubric_required": "\n".join(item["rubric_required"]),
                       "rubric_forbidden": "\n".join(item["rubric_forbidden"]),
                       **{c: "" for c in PASS_B_LABEL_COLUMNS}})

    def write(name: str, rows: list[dict]) -> None:
        with (out / name).open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    write(f"{args.tag}_key.csv", key_rows)
    for annotator in args.annotators:
        write(f"{args.tag}_passA_{annotator}.csv", a_rows)
        write(f"{args.tag}_passB_{annotator}.csv", b_rows)
    counts: dict[str, int] = {}
    for it in subset:
        counts[it["question_class"]] = counts.get(it["question_class"], 0) + 1
    print(f"{len(subset)} items of {len(items)} ({len(subset) / len(items):.0%}): {counts}")
    print(f"wrote sheets for {args.annotators} to {out}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--questions", default="data/questions_test.jsonl")
    p.add_argument("--corpus", default="data/corpus.jsonl")
    p.add_argument("--out-dir", default="data/labels")
    p.add_argument("--tag", default="agreement_v1")
    p.add_argument("--n-other", type=int, default=81)
    p.add_argument("--seed", type=int, default=13)
    p.add_argument("--annotators", nargs="+", default=["harshul", "parv"])
    build(p.parse_args())


if __name__ == "__main__":
    main()
