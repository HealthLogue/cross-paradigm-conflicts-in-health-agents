"""Where gold evidence is lost between retrieval and the conflict judge.

For each discordant test item and each paradigm the item needs, counts
whether a gold chunk is (1) anywhere in that paradigm's retrieved list,
(2) the top-ranked hit, and (3) the one chunk shown to the judge (the
strongest-evidence hit in position mode). Gold chunks were drafted by an
AI workflow and a non-gold chunk can still be on topic, so these are
audit signals, not exact recall.

    python -m src.judge_input_coverage --items data/questions_test.jsonl NAME=TRANSCRIPTS ...
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def _jsonl(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def coverage(items: list[dict], transcripts: list[dict]) -> dict:
    by_id = {t["item_id"]: t for t in transcripts}
    out = {"items": 0, "slots": 0, "gold_retrieved": 0, "gold_top": 0, "gold_shown": 0,
           "items_gold_shown_all": 0}
    for item in items:
        if item["agreement_label"] != "discordant":
            continue
        t = by_id[item["id"]]
        gold = set(item["gold_chunk_ids"])
        # With fewer than two paradigms the judge is never called, so nothing is shown.
        judged = t["conflict"].get("n_paradigms", 0) >= 2
        shown = {p["paradigm"]: p.get("chunk_id", "") for p in t["conflict"].get("positions", [])}
        if judged and not any(shown.values()):
            raise ValueError(f"{item['id']}: transcript does not record the chunk the judge saw")
        if not judged:
            shown = {}
        out["items"] += 1
        all_shown = True
        for paradigm in item["relevant_paradigms"]:
            hits = [h["chunk_id"] for h in t["retrieved"].get(paradigm, [])]
            out["slots"] += 1
            out["gold_retrieved"] += any(h in gold for h in hits)
            out["gold_top"] += bool(hits) and hits[0] in gold
            seen = shown.get(paradigm, "") in gold
            out["gold_shown"] += seen
            all_shown &= seen
        out["items_gold_shown_all"] += all_shown
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--items", default="data/questions_test.jsonl")
    ap.add_argument("--out", default="")
    ap.add_argument("runs", nargs="+", help="NAME=path/to/transcripts.jsonl")
    args = ap.parse_args()
    items = _jsonl(args.items)
    rows = []
    for run in args.runs:
        name, path = run.split("=", 1)
        rows.append({"run": name, **coverage(items, _jsonl(path))})
    cols = list(rows[0])
    print(" ".join(f"{c:>20}" for c in cols))
    for r in rows:
        print(" ".join(f"{r[c]:>20}" for c in cols))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
