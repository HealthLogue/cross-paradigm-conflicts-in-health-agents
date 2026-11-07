"""Main evaluation entry point.

Runs one or more systems over the frozen eval split, writes per-item JSONL
transcripts plus a metrics CSV whose columns match the paper's results table.

    python -m src.run_eval --config configs/default.yaml
    python -m src.run_eval --systems paradigm_aware generic_rag no_retrieval
    python -m src.run_eval --policies silent_arbitration selective_disclosure
    python -m src.run_eval --no-asr-biasing   # the ablation row
    python -m src.run_eval --nli              # real NLI entailment instead of lexical proxy
    python -m src.run_eval --conflict-detector nli   # NLI conflict detector instead of stance cues
    python -m src.run_eval --conflict-detector llm --budget-usd 1   # question-aware LLM judge (billed)
    python -m src.run_eval --no-evidence-level       # the "- evidence-level field" ablation row
    python -m src.run_eval --llm-judge        # LLM judge alongside (not instead of) lexical rubric_score
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from .agent import CrossParadigmAgent
from .asr import entity_accuracy, load_lexicon, transcribe
from .build_evalset import load_evalset
from .llm_clients import BudgetExceeded, BudgetTracker
from .llm_judge import llm_rubric_score, opposite_provider
from .metrics import bootstrap_metric_cis, compute_all
from .provenance import load_corpus
from .retrieve import build_retriever


def load_config(path: str | Path) -> dict:
    """Minimal YAML reader so the repo has no hard yaml dependency.

    Handles the flat key: value and nested two-level shape used by
    configs/default.yaml. If you grow the config, `pip install pyyaml` and
    swap this for yaml.safe_load.
    """
    try:
        import yaml

        with open(path, encoding="utf-8") as fh:
            return yaml.safe_load(fh)
    except ImportError:
        pass

    config: dict = {}
    section = None
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.split("#")[0].rstrip()
            if not line.strip():
                continue
            indented = line.startswith((" ", "\t"))
            key, _, value = line.strip().partition(":")
            value = value.strip()
            if not value:
                section = key.strip()
                config[section] = {}
                continue
            parsed: object = value.strip('"\'')
            if value in ("true", "false"):
                parsed = value == "true"
            elif value.replace(".", "", 1).isdigit():
                parsed = float(value) if "." in value else int(value)
            if indented and section:
                config[section][key.strip()] = parsed
            else:
                config[key.strip()] = parsed
                section = None
    return config


def run_system(system: str, policy: str, items: list[dict], chunks, config: dict,
               use_biasing: bool, use_safety: bool, out_dir: Path, supports_fn=None,
               budget: BudgetTracker | None = None, use_llm_judge: bool = False,
               seed: int | None = None) -> dict:
    conflict_cfg = config.get("conflict", {})
    detector = conflict_cfg.get("detector", "lexical")
    use_evidence_level = bool(conflict_cfg.get("use_evidence_level", True))
    conflict_llm_provider = (conflict_cfg.get("llm_provider")
                             or config.get("generation", {}).get("provider", ""))
    retriever = build_retriever(
        system, chunks,
        backend=config.get("retrieval", {}).get("backend", "tfidf"),
        model_name=config.get("retrieval", {}).get("model", ""),
        relative_pct=float(config.get("retrieval", {}).get("routing_relative_pct", 0.35)),
        absolute_min=float(config.get("retrieval", {}).get("routing_absolute_min", 0.0)),
        routing_score=config.get("retrieval", {}).get("routing_score", "rrf_top"),
        slot_split=config.get("retrieval", {}).get("slot_split", "per_paradigm"),
    )
    generation = config.get("generation", {})
    backend = generation.get("backend", "extractive")
    provider = generation.get("provider", "")
    model_name = (
        generation.get(f"{provider}_model", "") if backend == "api" and provider
        else generation.get("model", "")
    )
    agent = CrossParadigmAgent(
        retriever,
        policy=policy,
        generator=backend,
        model_name=model_name,
        k_per_paradigm=int(config.get("retrieval", {}).get("k_per_paradigm", 2)),
        use_safety_gate=use_safety,
        provider=provider,
        max_new_tokens=int(generation.get("max_new_tokens", 320)),
        budget=budget,
        conflict_detector=detector,
        use_evidence_level=use_evidence_level,
        nli_contradiction_margin=float(conflict_cfg.get("nli_contradiction_margin", 0.0)),
        conflict_llm_provider=conflict_llm_provider,
        conflict_judge_chunks=conflict_cfg.get("judge_chunks", "position"),
    )

    lexicon = load_lexicon(config.get("asr", {}).get("lexicon_path"))
    responses, entity_stats = [], []

    tag = f"{system}__{policy}" + ("" if use_biasing else "__nobias")
    tag += "" if detector == "lexical" else f"__{detector}"
    tag += "" if use_evidence_level else "__noevidence"
    tag += f"__seed{seed}" if seed is not None else ""
    log_path = out_dir / f"transcripts_{tag}.jsonl"
    with log_path.open("w", encoding="utf-8") as log:
        for item in items:
            # The spoken_variant stands in for an ASR hypothesis until you
            # have real audio. Week 8 replaces it with data/audio/<id>.wav.
            spoken = item.get("spoken_variant", item["query"])
            transcript = transcribe(
                item.get("audio_path"), spoken, lexicon, use_biasing=use_biasing
            )
            stats = entity_accuracy(item["query"], transcript.text, lexicon)
            if stats["accuracy"] is not None:
                entity_stats.append(stats["accuracy"])

            response = agent.answer(
                item["query"], transcript.text, transcript.repairs
            )
            responses.append(response)

            row = response.to_log()
            row["item_id"] = item["id"]
            row["question_class"] = item["question_class"]
            row["entity_accuracy"] = stats["accuracy"]
            log.write(json.dumps(row, ensure_ascii=False) + "\n")

    chunk_index = {c.chunk_id: c for c in chunks}
    if supports_fn is not None and hasattr(supports_fn, "prefetch"):
        supports_fn.prefetch([(cl.text, chunk_index[cid].text)
                              for r in responses for cl in r.claims
                              for cid in cl.cited_chunk_ids if cid in chunk_index])
    if supports_fn is not None:
        metrics = compute_all(responses, items, chunk_index, supports_fn=supports_fn)
    else:
        metrics = compute_all(responses, items, chunk_index)
    n_boot = int(config.get("evaluation", {}).get("bootstrap_samples", 0))
    if n_boot > 0:
        metrics.update(bootstrap_metric_cis(responses, items, chunk_index, n_boot=n_boot,
                                            **({"supports_fn": supports_fn} if supports_fn else {})))
    metrics["system"] = system
    metrics["policy"] = policy
    metrics["entailment_backend"] = "nli" if supports_fn is not None else "lexical"
    metrics["conflict_detector"] = detector
    metrics["evidence_level_field"] = use_evidence_level
    if detector == "llm":
        metrics["conflict_llm_provider"] = conflict_llm_provider
        metrics["conflict_judge_chunks"] = conflict_cfg.get("judge_chunks", "position")
        metrics["conflict_judge_errors"] = sum(r.conflict.judge_error for r in responses)
    if use_llm_judge:
        generation = config.get("generation", {})
        judge_provider = opposite_provider(generation.get("provider", ""))
        # Additive, not a replacement -- rubric_score (lexical) stays as-is so
        # no existing number changes. NOT hand-validated against human labels
        # (Decision 8); don't report this column until that's done.
        metrics["rubric_score_llm_judge"] = round(
            llm_rubric_score(responses, items, judge_provider, budget), 1
        )
        metrics["llm_judge_provider"] = judge_provider
    metrics["asr_biasing"] = use_biasing
    metrics["entity_asr_accuracy"] = (
        round(100 * sum(entity_stats) / len(entity_stats), 1) if entity_stats else None
    )
    return metrics


def aggregate_seeds(seed_metrics: list[dict]) -> dict:
    """Mean + population stdev across repeat runs of the same setting.

    Not a true random seed -- the api backend has no seed control exposed
    by either provider -- this repeats the identical config and averages
    over whatever residual run-to-run variance the API itself has (real:
    confirmed empirically, ~3/16 answers differ word-for-word between two
    runs of the same 16-item dev set even at temperature=0). Per Vizuara's
    2026-11-04 feedback: report the mean, not a single run, once that
    variance is non-zero.
    """
    if len(seed_metrics) == 1:
        return seed_metrics[0]

    agg = dict(seed_metrics[0])
    for key, value in seed_metrics[0].items():
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            continue
        values = [m[key] for m in seed_metrics if m.get(key) is not None]
        if not values:
            continue
        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        agg[key] = round(mean, 1) if isinstance(value, float) or mean != int(mean) else int(mean)
        # CI bounds are averaged over seeds; a stdev of a CI bound is noise.
        if not key.endswith(("_ci_lo", "_ci_hi")):
            agg[f"{key}_std"] = round(variance ** 0.5, 2)
    agg["n_seeds"] = len(seed_metrics)
    return agg


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the cross-paradigm agent.")
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--corpus", default=None)
    parser.add_argument("--questions", default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument("--systems", nargs="+", default=None)
    parser.add_argument("--policies", nargs="+", default=None)
    parser.add_argument("--no-asr-biasing", action="store_true")
    parser.add_argument("--no-safety-gate", action="store_true")
    parser.add_argument("--nli", action="store_true",
                         help="Use the NLI entailment model (src/entailment.py) for "
                              "citation_precision/unsupported_claim_rate instead of the "
                              "lexical-overlap proxy. Downloads a model on first use.")
    parser.add_argument("--conflict-detector", choices=("lexical", "nli", "llm"), default=None,
                         help="Override conflict.detector from the config. 'nli' reuses "
                              "the --nli entailment model (downloads on first use).")
    parser.add_argument("--no-evidence-level", action="store_true",
                         help="Ablation: conflict detection takes each paradigm's top-"
                              "retrieved chunk instead of its strongest-evidence chunk "
                              "(sets conflict.use_evidence_level=false).")
    parser.add_argument("--budget-usd", type=float, default=None,
                         help="Hard cap on real spend for this run, only enforced when "
                              "generation.backend is 'api' (src/llm_clients.py). The run "
                              "stops as soon as cumulative actual API usage would exceed "
                              "this; already-written rows/transcripts are kept.")
    parser.add_argument("--seeds", type=int, default=None,
                         help="Repeat each system/policy setting this many times and "
                              "report the mean plus a _std column per metric (defaults "
                              "to evaluation.seeds in the config, or 1). Not a true RNG "
                              "seed -- averages over the api backend's real residual "
                              "run-to-run variance at temperature=0.")
    parser.add_argument("--nli-cache", default=None,
                        help="JSONL file of NLI supports() decisions shared across runs (--nli).")
    parser.add_argument("--conflict-cache", default=None,
                         help="JSONL file of conflict-judge replies shared across runs "
                              "(detector=llm). Same prompt -> reused reply, not re-billed.")
    parser.add_argument("--llm-judge", action="store_true",
                         help="Also compute rubric_score_llm_judge (src/llm_judge.py) "
                              "using a judge from the OTHER provider than "
                              "generation.provider (Decision 8). Additive -- the "
                              "existing lexical rubric_score column is unchanged. NOT "
                              "hand-validated against human labels; don't report this "
                              "column until that's done (see llm_judge.hand_validate).")
    args = parser.parse_args()

    if args.llm_judge:
        print("--llm-judge: rubric_score_llm_judge is NOT hand-validated against human "
              "labels yet (Decision 8) -- treat it as exploratory, not reportable.\n")

    supports_fn = None
    if args.nli:
        from .entailment import nli_prefetch, nli_supports, nli_use_disk_cache
        nli_supports.prefetch = nli_prefetch
        supports_fn = nli_supports
        if args.nli_cache:
            nli_use_disk_cache(args.nli_cache)

    config = load_config(args.config)
    config.setdefault("conflict", {})
    if args.conflict_detector:
        config["conflict"]["detector"] = args.conflict_detector
    if args.no_evidence_level:
        config["conflict"]["use_evidence_level"] = False
    if args.conflict_cache:
        from .llm_conflict import use_disk_cache
        use_disk_cache(args.conflict_cache)
    data = config.get("data", {})
    corpus_path = args.corpus or data.get("corpus", "data/corpus.jsonl")
    questions_path = args.questions or data.get("questions", "data/questions.jsonl")
    out_dir = Path(args.out or config.get("output", {}).get("dir", "results"))
    out_dir.mkdir(parents=True, exist_ok=True)

    chunks = load_corpus(corpus_path)
    items = load_evalset(questions_path)
    print(f"Loaded {len(chunks)} chunks and {len(items)} eval items.\n")

    systems = args.systems or ["no_retrieval", "generic_rag", "paradigm_aware"]
    policies = args.policies or ["selective_disclosure"]
    n_seeds = args.seeds if args.seeds is not None else int(config.get("evaluation", {}).get("seeds", 1))

    uses_paid_api = (config.get("generation", {}).get("backend") == "api"
                     or config.get("conflict", {}).get("detector") == "llm"
                     or args.llm_judge)
    if uses_paid_api and args.budget_usd is None:
        raise SystemExit("This config makes paid API calls (api generator, llm conflict judge or "
                         "--llm-judge). Pass --budget-usd to set a hard cap.")
    budget = BudgetTracker(args.budget_usd) if args.budget_usd is not None else None

    rows = []
    stopped_early = False
    for system in systems:
        for policy in policies:
            seed_metrics = []
            try:
                for seed in range(n_seeds):
                    metrics = run_system(
                        system, policy, items, chunks, config,
                        use_biasing=not args.no_asr_biasing,
                        use_safety=not args.no_safety_gate,
                        out_dir=out_dir,
                        supports_fn=supports_fn,
                        budget=budget,
                        use_llm_judge=args.llm_judge,
                        seed=seed if n_seeds > 1 else None,
                    )
                    seed_metrics.append(metrics)
            except BudgetExceeded as e:
                print(f"\nStopping early -- {e}")
                print(f"{system:>16} / {policy:<22} did not finish; its transcripts file(s) "
                      f"hold only the items answered before the cap.")
                stopped_early = True
                if not seed_metrics:
                    break
            if not seed_metrics:
                break
            metrics = aggregate_seeds(seed_metrics)
            rows.append(metrics)
            seed_note = f" (n={len(seed_metrics)} seeds)" if len(seed_metrics) > 1 else ""
            print(
                f"{system:>16} / {policy:<22}{seed_note} "
                f"cite-P {metrics['citation_precision']:5.1f}  "
                f"para-P {metrics['paradigm_precision']:5.1f}  "
                f"para-R {metrics['paradigm_recall']:5.1f}  "
                f"unsup {metrics['unsupported_claim_rate']:5.1f}  "
                f"blend {metrics['silent_blending_rate']:5.1f}  "
                f"false-disc {metrics['false_disclosure_rate']:5.1f}  "
                f"escal {metrics['safety_escalation_recall']:5.1f}  "
                f"over-ref {metrics['over_refusal_rate']:5.1f}"
            )
            if stopped_early:
                break
        if stopped_early:
            break

    if budget is not None:
        print(f"\nAPI spend this run: ${budget.spent_usd:.4f} across {budget.calls} calls "
              f"(cap ${budget.limit_usd:.2f}).")

    if not rows:
        print("No systems finished -- nothing to write to metrics.csv.")
        return

    csv_path = out_dir / "metrics.csv"
    # Union over rows: a row that stopped early (budget) can lack _std /
    # n_seeds columns, and DictWriter would silently drop them from later rows.
    columns = [c for c in dict.fromkeys(k for r in rows for k in r) if c != "per_class"]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nWrote {csv_path} and per-system transcripts to {out_dir}/")
    print("Copy these rows into docs/experiments/log_template.md before you change anything.")
    print("\nReminder: escalation recall and over-refusal are reported together, always.")


if __name__ == "__main__":
    main()
