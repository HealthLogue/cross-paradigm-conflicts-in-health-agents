"""Recompute every logged run's metrics.csv from its committed transcripts.

Offline: no generator, judge or NLI model is called. Conflict, disclosure,
safety, paradigm and retrieval metrics are pure functions of the transcript
rows; citation_precision under --nli reads the committed NLI caches
(results/**/nli*_cache*.jsonl) and fails loudly on a missing pair rather
than loading the model. Prints every cell that differs from the committed
metrics.csv and exits non-zero if any does.

Usage:
    python -m src.recompute_metrics                 # every run under results/
    python -m src.recompute_metrics results/posthoc_test/nogate
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from .agent import AgentResponse
from .build_evalset import load_evalset
from .conflicts import ConflictReport
from .entailment import _pair_key
from .metrics import bootstrap_metric_cis, compute_all, supports
from .provenance import Claim, load_corpus
from .retrieve import Retrieved
from .run_eval import aggregate_seeds
from .safety import SafetyDecision

_TAG = re.compile(r"^transcripts_(?P<system>[a-z_]+?)__(?P<policy>[a-z_]+?)"
                  r"(?P<nobias>__nobias)?(?:__(?P<detector>llm|nli))?"
                  r"(?P<noev>__noevidence)?(?:__seed(?P<seed>\d+))?\.jsonl$")


def _response(row: dict, chunk_index: dict) -> AgentResponse:
    c = row["conflict"]
    return AgentResponse(
        query=row["query"], transcript=row["transcript"], answer=row["answer"],
        claims=[Claim(x["text"], list(x["cites"]), x.get("claim_type", "recommendation"))
                for x in row["claims"]],
        retrieved={p: [Retrieved(chunk_index[h["chunk_id"]], h["score"]) for h in hits]
                   for p, hits in row["retrieved"].items()},
        conflict=ConflictReport(is_discordant=c["is_discordant"], positions=[],
                                n_paradigms_present=c.get("n_paradigms", 0),
                                detector=c.get("detector", "lexical"),
                                judge_error=c.get("judge_error", False)),
        policy_decision=row["policy"],
        safety=SafetyDecision(row["safety"]["category"], row["safety"]["escalate"],
                              row["safety"]["bounded"], ""),
        latency_s=row["latency_s"], asr_repairs=row.get("asr_repairs", []),
    )


def _cached_nli(caches: dict[str, bool]):
    def supports_fn(claim_text: str, chunk_text: str) -> bool:
        key = _pair_key(chunk_text, claim_text)
        if key not in caches:
            raise KeyError("NLI pair not in any committed cache; cannot recompute offline")
        return caches[key]
    return supports_fn


def _metrics(rows, items_by_id, chunk_index, supports_fn, n_boot) -> dict:
    responses = [_response(r, chunk_index) for r in rows]
    items = [items_by_id[r["item_id"]] for r in rows]
    m = compute_all(responses, items, chunk_index, supports_fn=supports_fn)
    if n_boot:
        m.update(bootstrap_metric_cis(responses, items, chunk_index, n_boot=n_boot,
                                      supports_fn=supports_fn))
    acc = [r["entity_accuracy"] for r in rows if r.get("entity_accuracy") is not None]
    m["entity_asr_accuracy"] = round(100 * sum(acc) / len(acc), 1) if acc else None
    m["conflict_judge_errors"] = sum(bool(r["conflict"].get("judge_error")) for r in rows)
    return m


def _same(a: str, b) -> bool:
    if b is None:
        return a in ("", "None")
    try:
        return abs(float(a) - float(b)) < 1e-9
    except ValueError:
        return a == str(b)


def recompute(run_dir: Path, items_by_id, chunk_index, nli_cache) -> list[str]:
    groups: dict[tuple, dict[int, Path]] = defaultdict(dict)
    for path in sorted(run_dir.glob("transcripts_*.jsonl")):
        t = _TAG.match(path.name)
        if not t:
            return [f"{path}: unrecognised transcript name"]
        key = (t["system"], t["policy"], not t["nobias"], t["detector"] or "lexical",
               not t["noev"])
        groups[key][int(t["seed"] or 0)] = path
    with (run_dir / "metrics.csv").open(encoding="utf-8") as fh:
        committed = list(csv.DictReader(fh))
    problems = []
    for (system, policy, biasing, detector, evidence), seeds in groups.items():
        match = [r for r in committed if r["system"] == system and r["policy"] == policy
                 and r.get("asr_biasing", "True") == str(biasing)
                 and r.get("conflict_detector", "lexical") == detector
                 and r.get("evidence_level_field", "True") == str(evidence)]
        label = f"{run_dir} {system}/{policy}/{detector}" + ("" if evidence else "/noevidence") \
            + ("" if biasing else "/nobias")
        if len(match) != 1:
            problems.append(f"{label}: {len(match)} matching metrics.csv rows")
            continue
        row = match[0]
        supports_fn = _cached_nli(nli_cache) if row.get("entailment_backend") == "nli" else supports
        n_boot = 2000 if "conflict_detection_f1_ci_lo" in row else 0
        per_seed = []
        for seed in sorted(seeds):
            with seeds[seed].open(encoding="utf-8") as fh:
                rows = [json.loads(line) for line in fh if line.strip()]
            per_seed.append(_metrics(rows, items_by_id, chunk_index, supports_fn, n_boot))
        got = aggregate_seeds(per_seed)
        diffs = [f"{k}: logged {row[k]} vs recomputed {got[k]}" for k in row
                 if k in got and k != "per_class" and not _same(row[k], got[k])]
        problems += [f"{label}: {d}" for d in diffs]
        print(f"{label}: {len(per_seed)} seed(s), {len(rows)} items, "
              f"{'OK' if not diffs else f'{len(diffs)} differing cells'}")
    return problems


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("runs", nargs="*", help="run directories (default: every run under results/)")
    args = ap.parse_args()
    runs = [Path(r) for r in args.runs] or sorted(
        {p.parent for p in Path("results").rglob("transcripts_*.jsonl")
         if (p.parent / "metrics.csv").exists()})
    chunk_index = {c.chunk_id: c for c in load_corpus("data/corpus.jsonl")}
    items_by_id = {i["id"]: i for f in ("data/questions.jsonl", "data/questions_test.jsonl")
                   for i in load_evalset(f)}
    nli_cache: dict[str, bool] = {}
    for path in Path("results").rglob("nli*cache*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                k, v = json.loads(line)
            except ValueError:
                continue
            nli_cache[k] = bool(v)
    problems = []
    for run in runs:
        problems += recompute(run, items_by_id, chunk_index, nli_cache)
    print("\n".join(["", f"{len(problems)} differences:"] + problems) if problems
          else "\nEvery recomputed cell matches the committed metrics.csv.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
