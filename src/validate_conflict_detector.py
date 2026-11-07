"""Hand-validation harness for the conflict detector (Table 1r).

Scores each detector twice on the dev split, so detector quality is reported
separately from retrieval quality:
  gold      positions built from each item's gold_chunk_ids -- isolates the
            detector, since retrieval cannot hide a disagreement here
  pipeline  positions from the configured retrievers, exactly as run_eval.py
            would see them (extractive generator, so zero API cost)

Writes a per-item CSV with the sentence pair each NLI decision fired on, so a
person can read whether a flagged "contradiction" is a real cross-paradigm
disagreement or an artefact. Dev split only: never point this at the frozen
test set to choose a detector or margin. The one allowed test-split use is
`--questions data/questions_test.jsonl --gold-only`, a read-only diagnostic
that splits Phase 9 conflict misses into judge vs. retrieval (Table 1w).

    python -m src.validate_conflict_detector --config configs/default.yaml
    python -m src.validate_conflict_detector --detectors llm --llm-provider anthropic --budget-usd 1
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .agent import CrossParadigmAgent
from .asr import load_lexicon, transcribe
from .build_evalset import load_evalset
from .conflicts import DETECTORS, detect_conflict
from .llm_clients import BudgetTracker
from .metrics import conflict_detection_f1, false_disclosure_rate, silent_blending_rate
from .provenance import load_corpus
from .retrieve import Retrieved, build_retriever
from .run_eval import load_config

DEFAULT_DETECTORS = ["lexical", "nli"]


def _gold_retrieved(item: dict, chunk_index: dict) -> dict[str, list[Retrieved]]:
    by_paradigm: dict[str, list[Retrieved]] = {}
    for cid in item.get("gold_chunk_ids", []):
        chunk = chunk_index[cid]
        by_paradigm.setdefault(chunk.paradigm, []).append(Retrieved(chunk, 1.0))
    return by_paradigm


def _confusion(preds: list[bool], items: list[dict]) -> dict:
    gold = [i.get("agreement_label") == "discordant" for i in items]
    tp = sum(p and g for p, g in zip(preds, gold))
    fp = sum(p and not g for p, g in zip(preds, gold))
    fn = sum(g and not p for p, g in zip(preds, gold))
    f1 = 200 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "conflict_detection_f1": round(f1, 1)}


def _top_contradiction(report) -> dict:
    if report.detector == "llm":
        return {"llm_reason": report.reason, "llm_conflict_type": report.conflict_type,
                "llm_judge_error": int(report.judge_error),
                "llm_stances": ";".join(f"{p.paradigm}={p.stance}" for p in report.positions)}
    if not report.contradictions:
        return {"nli_pair": "", "nli_margin": "", "nli_premise": "", "nli_hypothesis": ""}
    c = max(report.contradictions, key=lambda c: c.margin)
    return {"nli_pair": "+".join(c.paradigms), "nli_margin": c.margin,
            "nli_premise": c.premise, "nli_hypothesis": c.hypothesis}


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate conflict detectors on the dev split.")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--out", default="results/conflict_detector_validation")
    parser.add_argument("--detectors", nargs="+", choices=DETECTORS, default=DEFAULT_DETECTORS)
    parser.add_argument("--llm-provider", choices=("openai", "anthropic"), default=None,
                        help="Provider for --detectors llm (default: conflict.llm_provider).")
    parser.add_argument("--budget-usd", type=float, default=None,
                        help="Hard spend cap for the llm detector (always set it).")
    parser.add_argument("--questions", default=None,
                        help="Eval items (default: data.questions from the config).")
    parser.add_argument("--gold-only", action="store_true",
                        help="Skip the pipeline setting; score gold chunks only.")
    parser.add_argument("--conflict-cache", default=None,
                        help="JSONL cache of llm judge replies (shared with run_eval).")
    args = parser.parse_args()
    if args.conflict_cache:
        from .llm_conflict import use_disk_cache
        use_disk_cache(args.conflict_cache)

    config = load_config(args.config)
    data, retrieval = config.get("data", {}), config.get("retrieval", {})
    margin = float(config.get("conflict", {}).get("nli_contradiction_margin", 0.0))
    llm_provider = args.llm_provider or config.get("conflict", {}).get("llm_provider", "")
    budget = BudgetTracker(args.budget_usd) if args.budget_usd is not None else None
    variants = [(d, ev) for ev in (True, False) for d in args.detectors]
    chunks = load_corpus(data.get("corpus", "data/corpus.jsonl"))
    items = load_evalset(args.questions or data.get("questions", "data/questions.jsonl"))
    chunk_index = {c.chunk_id: c for c in chunks}
    lexicon = load_lexicon(config.get("asr", {}).get("lexicon_path"))
    transcripts = [
        transcribe(i.get("audio_path"), i.get("spoken_variant", i["query"]), lexicon,
                   use_biasing=True).text
        for i in items
    ]
    print(f"Items: {len(items)}. NLI contradiction margin: {margin}")

    summary, per_item = [], {i["id"]: {"item_id": i["id"], "agreement_label": i["agreement_label"]}
                             for i in items}

    for detector, use_evidence in variants:
        name = detector + ("" if use_evidence else "_noevidence")
        reports = [detect_conflict(_gold_retrieved(i, chunk_index), detector, use_evidence, margin,
                                   query=i["query"], llm_provider=llm_provider, budget=budget)
                   for i in items]
        summary.append({"setting": "gold_chunks", "system": "-", "detector": detector,
                        "evidence_level_field": use_evidence,
                        **_confusion([r.is_discordant for r in reports], items)})
        for item, report in zip(items, reports):
            per_item[item["id"]][f"gold_{name}"] = int(report.is_discordant)
            if detector in ("nli", "llm") and use_evidence:
                per_item[item["id"]].update(
                    {f"gold_{k}": v for k, v in _top_contradiction(report).items()})

        for system in () if args.gold_only else ("generic_rag", "paradigm_aware"):
            retriever = build_retriever(
                system, chunks, backend=retrieval.get("backend", "tfidf"),
                model_name=retrieval.get("model", ""),
                relative_pct=float(retrieval.get("routing_relative_pct", 0.35)),
                absolute_min=float(retrieval.get("routing_absolute_min", 0.0)),
                routing_score=retrieval.get("routing_score", "rrf_top"),
                slot_split=retrieval.get("slot_split", "per_paradigm"),
            )
            agent = CrossParadigmAgent(
                retriever, policy="selective_disclosure", generator="extractive",
                k_per_paradigm=int(retrieval.get("k_per_paradigm", 2)), use_safety_gate=False,
                conflict_detector=detector, use_evidence_level=use_evidence,
                nli_contradiction_margin=margin, conflict_llm_provider=llm_provider,
                budget=budget,
            )
            responses = [agent.answer(i["query"], t) for i, t in zip(items, transcripts)]
            f1 = conflict_detection_f1(responses, items)
            summary.append({
                "setting": "pipeline", "system": system, "detector": detector,
                "evidence_level_field": use_evidence,
                **_confusion([r.conflict.is_discordant for r in responses], items),
                "silent_blending_rate": round(silent_blending_rate(responses, items), 1),
                "false_disclosure_rate": round(false_disclosure_rate(responses, items), 1),
            })
            assert round(f1["f1"], 1) == summary[-1]["conflict_detection_f1"]
            for item, r in zip(items, responses):
                per_item[item["id"]][f"{system}_{name}"] = int(r.conflict.is_discordant)
                if detector in ("nli", "llm") and use_evidence and system == "paradigm_aware":
                    per_item[item["id"]].update(
                        {f"pipeline_{k}": v for k, v in _top_contradiction(r.conflict).items()})

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    columns = ["setting", "system", "detector", "evidence_level_field", "tp", "fp", "fn",
               "conflict_detection_f1", "silent_blending_rate", "false_disclosure_rate"]
    suffix = "" if args.detectors == DEFAULT_DETECTORS else "_" + "_".join(args.detectors)
    with (out / f"summary{suffix}.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, restval="")
        writer.writeheader()
        writer.writerows(summary)
    rows = list(per_item.values())
    fields = list(dict.fromkeys(k for r in rows for k in r))
    with (out / f"per_item{suffix}.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, restval="")
        writer.writeheader()
        writer.writerows(rows)

    for row in summary:
        print("  ".join(f"{k}={row.get(k, '')}" for k in columns))
    if budget is not None:
        print(f"\nAPI spend: ${budget.spent_usd:.4f} across {budget.calls} calls.")
    print(f"\nWrote {out}/summary{suffix}.csv and {out}/per_item{suffix}.csv -- read what each "
          f"detector fired on (NLI sentence pairs, LLM reasons) before trusting its F1.")


if __name__ == "__main__":
    main()
