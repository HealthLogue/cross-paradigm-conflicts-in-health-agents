"""Paired exact McNemar tests between two runs on the same items.

Reads seed-0 transcripts (conflict decisions are seed-independent, Table 1ac)
and compares disclosure decisions item by item on the two populations the
conflict metrics use: discordant items (silent blending) and concordant +
single items (false disclosure, same 228-item denominator as the metric).

Usage:
  python -m src.paired_tests A.jsonl B.jsonl [--items data/questions_test.jsonl]
"""
from __future__ import annotations

import argparse
import json
from math import comb


def exact_mcnemar(only_a: int, only_b: int) -> float:
    """Two-sided exact binomial test on the discordant pairs."""
    n = only_a + only_b
    if n == 0:
        return 1.0
    k = min(only_a, only_b)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def load_disclosures(path: str) -> dict[str, bool]:
    with open(path, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    return {r["item_id"]: bool(r["policy"]["disclose"]) for r in rows}


def compare(a: dict[str, bool], b: dict[str, bool], items: list[dict]) -> dict[str, dict]:
    if set(a) != set(b):
        raise ValueError("Runs cover different items")
    groups = {
        "discordant (caught)": [i for i in items if i.get("agreement_label") == "discordant"],
        "concordant+single (false alarm)": [
            i for i in items if i.get("agreement_label") in ("concordant", "single")],
        "concordant only (false alarm)": [
            i for i in items if i.get("agreement_label") == "concordant"],
    }
    out = {}
    for name, group in groups.items():
        ids = [i["id"] for i in group if i["id"] in a]
        only_a = sum(a[x] and not b[x] for x in ids)
        only_b = sum(b[x] and not a[x] for x in ids)
        out[name] = {"n": len(ids), "a_total": sum(a[x] for x in ids),
                     "b_total": sum(b[x] for x in ids), "only_a": only_a,
                     "only_b": only_b, "p": round(exact_mcnemar(only_a, only_b), 3)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run_a")
    ap.add_argument("run_b")
    ap.add_argument("--items", default="data/questions_test.jsonl")
    args = ap.parse_args()
    with open(args.items, encoding="utf-8") as fh:
        items = [json.loads(line) for line in fh if line.strip()]
    for name, row in compare(load_disclosures(args.run_a), load_disclosures(args.run_b), items).items():
        print(f"{name}: n={row['n']} A={row['a_total']} B={row['b_total']} "
              f"only_A={row['only_a']} only_B={row['only_b']} exact McNemar p={row['p']}")


if __name__ == "__main__":
    main()
