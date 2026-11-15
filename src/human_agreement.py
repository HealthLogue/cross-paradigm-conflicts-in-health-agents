"""Score the human check of the conflict judge (V10).

Reads the two filled sheets from `src.make_label_sheet` plus its key and
reports, each with n and a 2000-sample bootstrap 95% CI over items:

- Harshul vs Parv: Cohen's kappa (inter-annotator agreement);
- the judge vs each human and vs the consensus (items where both humans
  agree): kappa, and precision / recall / F1 with the human as reference;
- each human vs the gold `agreement_label` (discordant = yes), which says
  how far the test labels themselves hold up on these chunks.

A sheet left entirely blank counts as not returned: it is skipped, and the
rows that need it (human vs human, consensus) are left out. A partly
filled sheet is still an error.

    python -m src.human_agreement --labels data/labels [--out results/human_agreement.csv]
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path

from .make_label_sheet import ANNOTATORS

TYPES = {"recommendation", "evidence_gap", "mechanism"}
N_BOOT = 2000
SEED = 0


def cohen_kappa(a: list[bool], b: list[bool]) -> float:
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def prf(pred: list[bool], ref: list[bool]) -> tuple[float, float, float]:
    tp = sum(p and r for p, r in zip(pred, ref))
    fp = sum(p and not r for p, r in zip(pred, ref))
    fn = sum(r and not p for p, r in zip(pred, ref))
    precision = tp / (tp + fp) if tp + fp else float("nan")
    recall = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else float("nan")
    return precision, recall, f1


def compare(pred: list[bool], ref: list[bool], n_boot: int = N_BOOT, seed: int = SEED) -> dict:
    """Point estimates and percentile CIs; resamples that leave a statistic
    undefined (e.g. no positives) are dropped from that statistic's CI."""
    def stats(p, r):
        return {"kappa": cohen_kappa(p, r), "agreement": sum(x == y for x, y in zip(p, r)) / len(p),
                **dict(zip(("precision", "recall", "f1"), prf(p, r)))}

    point = stats(pred, ref)
    rng, n = random.Random(seed), len(pred)
    boots = {k: [] for k in point}
    for _ in range(n_boot):
        idx = [rng.randrange(n) for _ in range(n)]
        for k, v in stats([pred[i] for i in idx], [ref[i] for i in idx]).items():
            if not math.isnan(v):
                boots[k].append(v)
    out = {"n": n, "pred_yes": sum(pred), "ref_yes": sum(ref)}
    for k, v in point.items():
        vals = sorted(boots[k])
        lo = vals[int(0.025 * len(vals))] if vals else float("nan")
        hi = vals[min(len(vals) - 1, int(0.975 * len(vals)))] if vals else float("nan")
        out[k], out[f"{k}_lo"], out[f"{k}_hi"] = point[k], lo, hi
    return out


def _rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def load_labels(labels_dir: str) -> list[dict]:
    """One record per key item, with each annotator's yes/no; raises on any
    blank or invalid answer, so a half-filled sheet is never scored."""
    d = Path(labels_dir)
    key = _rows(d / "key.csv")
    sheets = {name: {int(r["row"]): r for r in _rows(d / f"sheet_{name}.csv")} for name in ANNOTATORS}
    returned = [n for n in ANNOTATORS
                if any(r["disagree"].strip() or r["type"].strip() for r in sheets[n].values())]
    if not returned:
        raise ValueError(f"no sheet in {labels_dir} has any answers")
    records = []
    for k in key:
        rec = {"item_id": k["item_id"], "judge": k["judge_is_discordant"] == "True",
               "judge_type": k["judge_conflict_type"] or "none",
               "gold": k["agreement_label"] == "discordant", "gold_label": k["agreement_label"]}
        for name in returned:
            r = sheets[name][int(k[f"{name}_row"])]
            disagree, kind = r["disagree"].strip().lower(), r["type"].strip().lower()
            if disagree not in ("yes", "no") or (disagree == "yes" and kind not in TYPES):
                raise ValueError(f"sheet_{name}.csv row {r['row']}: disagree={r['disagree']!r} "
                                 f"type={r['type']!r}")
            rec[name], rec[f"{name}_type"] = disagree == "yes", kind if disagree == "yes" else "none"
        records.append(rec)
    return records


def returned_annotators(records: list[dict]) -> list[str]:
    return [n for n in ANNOTATORS if n in records[0]]


def score(records: list[dict], n_boot: int = N_BOOT) -> list[dict]:
    humans = returned_annotators(records)
    col = lambda name, rs=records: [r[name] for r in rs]  # noqa: E731
    rows = []
    if len(humans) == 2:
        a, b = humans
        both = [r for r in records if r[a] == r[b]]
        rows.append(("human_vs_human", f"{a} vs {b}", col(a), col(b)))
    rows += [("judge_vs_human", f"judge vs {h}", col("judge"), col(h)) for h in humans]
    if len(humans) == 2:
        rows.append(("judge_vs_human", "judge vs consensus", col("judge", both), col(a, both)))
    rows += [("human_vs_gold", f"{h} vs gold", col(h), col("gold")) for h in humans]
    rows.append(("judge_vs_gold", "judge vs gold", col("judge"), col("gold")))
    return [{"group": g, "comparison": name, **compare(p, r, n_boot)} for g, name, p, r in rows]


def disagreements(records: list[dict], human: str) -> dict[str, dict[str, int]]:
    """Where the judge and one human part ways: the judge's conflict type on
    its false alarms, the human's type on the judge's misses, and the gold
    label of each item the judge calls discordant."""
    out = {"judge_yes_human_no": {}, "human_yes_judge_no": {}, "judge_yes_by_gold_label": {}}

    def bump(group: str, key: str) -> None:
        out[group][key] = out[group].get(key, 0) + 1

    for r in records:
        if r["judge"] and not r[human]:
            bump("judge_yes_human_no", r["judge_type"])
        if r[human] and not r["judge"]:
            bump("human_yes_judge_no", r[f"{human}_type"])
        if r["judge"]:
            bump("judge_yes_by_gold_label", r["gold_label"])
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--labels", default="data/labels")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    records = load_labels(args.labels)
    humans = returned_annotators(records)
    print(f"sheets returned: {', '.join(humans)}")
    results = score(records)
    print(f"{'comparison':22} {'n':>3} {'kappa [95% CI]':>22} {'P':>6} {'R':>6} {'F1':>6} {'agree':>6}")
    for r in results:
        print(f"{r['comparison']:22} {r['n']:3d} {r['kappa']:6.2f} [{r['kappa_lo']:5.2f}, {r['kappa_hi']:5.2f}]"
              f" {r['precision']:6.2f} {r['recall']:6.2f} {r['f1']:6.2f} {r['agreement']:6.2f}")
    for h in humans:
        for group, counts in disagreements(records, h).items():
            print(f"{h} {group}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(results[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(results)


if __name__ == "__main__":
    main()
