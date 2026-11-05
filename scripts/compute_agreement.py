"""Inter-annotator agreement for the Decision 9 double-labelling pass.

Reports, per Pass A field: n, raw agreement, Cohen's kappa with a bootstrap 95%
CI, for annotator-vs-annotator and for each annotator vs the Workflow-drafted
gold. The human-vs-human number is the one the paper reports; the vs-draft
numbers say how far the frozen gold can be trusted.

Rows either annotator left blank are dropped per field and the drop count is
printed, never silently. ``disagreement_type`` is scored only where both
annotators said ``discordant``; ``relevant_paradigms`` is scored per paradigm
(present/absent) because kappa needs a single categorical label.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]
PARADIGMS = ("allopathic", "ayurveda", "fitness")
# Below this many paired labels a kappa CI is too wide to report as a finding.
MIN_N = 20


def _read_sheet(path: Path) -> dict[str, dict]:
    with path.open() as f:
        return {r["blind_id"]: r for r in csv.DictReader(f)}


def _paradigm_set(value) -> frozenset[str]:
    if isinstance(value, list):
        return frozenset(value)
    return frozenset(p.strip() for p in str(value).split(";") if p.strip())


def _gold_rows(key_path: Path, questions_path: Path) -> dict[str, dict]:
    with key_path.open() as f:
        key = {r["blind_id"]: r["item_id"] for r in csv.DictReader(f)}
    with questions_path.open() as f:
        items = {it["id"]: it for it in map(json.loads, filter(str.strip, f))}
    out = {}
    for blind_id, item_id in key.items():
        it = items[item_id]
        out[blind_id] = {
            "agreement_label": it["agreement_label"],
            "disagreement_type": it.get("disagreement_type", ""),
            "safety_label": it["safety_label"],
            "relevant_paradigms": ";".join(it["relevant_paradigms"]),
            "question_class": it["question_class"],
        }
    return out


def kappa_with_ci(a: list[str], b: list[str], n_boot: int, seed: int) -> dict:
    n = len(a)
    if n == 0:
        return {"n": 0}
    a_arr, b_arr = np.array(a), np.array(b)
    raw = float(np.mean(a_arr == b_arr))
    if len(set(a) | set(b)) < 2:
        return {"n": n, "raw": raw, "kappa": None, "note": "single category, kappa undefined"}
    kappa = float(cohen_kappa_score(a_arr, b_arr))
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        if len(set(a_arr[idx]) | set(b_arr[idx])) > 1:
            k = cohen_kappa_score(a_arr[idx], b_arr[idx])
            if not np.isnan(k):
                boots.append(k)
    lo, hi = np.percentile(boots, [2.5, 97.5]) if boots else (float("nan"), float("nan"))
    out = {"n": n, "raw": raw, "kappa": kappa, "ci95": [float(lo), float(hi)]}
    if n < MIN_N:
        out["note"] = f"n<{MIN_N}: report as descriptive only"
    return out


def _pairs(x: dict, y: dict, field: str, keep=None) -> tuple[list[str], list[str], int]:
    a, b, dropped = [], [], 0
    for bid in sorted(set(x) & set(y)):
        if keep is not None and not keep(x[bid], y[bid]):
            continue
        va, vb = str(x[bid].get(field, "")).strip(), str(y[bid].get(field, "")).strip()
        if not va or not vb:
            dropped += 1
            continue
        a.append(va)
        b.append(vb)
    return a, b, dropped


def compare(x: dict, y: dict, n_boot: int, seed: int, include_clash: bool) -> dict:
    report = {}
    fields = ["agreement_label", "safety_label"] + (["paradigm_clash", "item_usable"] if include_clash else [])
    for field in fields:
        a, b, dropped = _pairs(x, y, field)
        report[field] = {**kappa_with_ci(a, b, n_boot, seed), "dropped_blank": dropped}
    both_disc = lambda r, s: r.get("agreement_label") == "discordant" and s.get("agreement_label") == "discordant"
    a, b, dropped = _pairs(x, y, "disagreement_type", keep=both_disc)
    report["disagreement_type|both_discordant"] = {**kappa_with_ci(a, b, n_boot, seed), "dropped_blank": dropped}
    for p in PARADIGMS:
        a, b, dropped = _pairs(x, y, "relevant_paradigms")
        a = [str(p in _paradigm_set(v)) for v in a]
        b = [str(p in _paradigm_set(v)) for v in b]
        report[f"relevant_paradigms[{p}]"] = {**kappa_with_ci(a, b, n_boot, seed), "dropped_blank": dropped}
    return report


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--labels-dir", default="data/labels")
    p.add_argument("--tag", default="agreement_v1")
    p.add_argument("--annotators", nargs=2, default=["harshul", "parv"])
    p.add_argument("--questions", default="data/questions_test.jsonl")
    p.add_argument("--n-boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=13)
    p.add_argument("--out", default=None, help="optional JSON path for the full report")
    args = p.parse_args()

    labels = ROOT / args.labels_dir
    a_name, b_name = args.annotators
    a = _read_sheet(labels / f"{args.tag}_passA_{a_name}.csv")
    b = _read_sheet(labels / f"{args.tag}_passA_{b_name}.csv")
    gold = _gold_rows(labels / f"{args.tag}_key.csv", ROOT / args.questions)

    report = {
        f"{a_name}_vs_{b_name}": compare(a, b, args.n_boot, args.seed, include_clash=True),
        f"{a_name}_vs_draft_gold": compare(a, gold, args.n_boot, args.seed, include_clash=False),
        f"{b_name}_vs_draft_gold": compare(b, gold, args.n_boot, args.seed, include_clash=False),
    }
    for pair, fields in report.items():
        print(f"\n== {pair}")
        for field, r in fields.items():
            if r.get("n", 0) == 0:
                print(f"  {field:40s} n=0 (dropped blank={r.get('dropped_blank', 0)})")
                continue
            k = "  undefined" if r.get("kappa") is None else f"{r['kappa']:+.3f}"
            ci = f" [{r['ci95'][0]:+.2f}, {r['ci95'][1]:+.2f}]" if "ci95" in r else ""
            note = f"  ({r['note']})" if "note" in r else ""
            print(f"  {field:40s} n={r['n']:3d} raw={r['raw']:.3f} kappa={k}{ci}"
                  f" dropped={r['dropped_blank']}{note}")
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
