#!/usr/bin/env bash
# Phase 9: headline runs on the FROZEN test split (data/questions_test.jsonl).
# Nothing here tunes anything; every choice was fixed on the dev split first
# (conflict judge prompt v3: Table 1t; routing threshold: Table 1u).
#
# Generator: gpt-4o-mini (api_openai.yaml) for every table, plus the main
# comparison repeated with claude-haiku-4-5 (api_anthropic.yaml) as a second
# generator. Conflict detector: llm judge, always anthropic claude-haiku-4-5
# (the hand-checked one), its replies shared via one cache file. --nli = real
# entailment for citation_precision. 3 seeds and bootstrap CIs come from the
# configs (evaluation.seeds / bootstrap_samples). Runs go in parallel.
set -euo pipefail
cd "$(dirname "$0")/.."

PY=${PY:-python}
Q=data/questions_test.jsonl
OUT=results/phase9
CACHE=$OUT/conflict_judge_cache.jsonl
mkdir -p "$OUT/logs"
# ~13 torch processes on one box: without this each one grabs every core and
# they thrash (load ~50 on 8 cores). Speed only; numbers are unaffected.
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-1} MKL_NUM_THREADS=${MKL_NUM_THREADS:-1}

run() {  # run <name> <budget_usd> <run_eval args...>
  local name=$1 budget=$2; shift 2
  # Finished runs are kept (rerunning re-bills the generator for nothing).
  [ -f "$OUT/$name/metrics.csv" ] && { echo "skip $name (done)"; return; }
  "$PY" -m src.run_eval --questions "$Q" --nli --conflict-cache "$CACHE" \
    --nli-cache "$OUT/nli_supports_cache.jsonl" \
    --budget-usd "$budget" --out "$OUT/$name" "$@" > "$OUT/logs/$name.log" 2>&1 &
}

# Table 1: three systems, two generators.
for sys in no_retrieval generic_rag paradigm_aware; do
  run "main_openai_$sys"    3 --config configs/api_openai.yaml    --systems "$sys"
  run "main_anthropic_$sys" 4 --config configs/api_anthropic.yaml --systems "$sys"
done
# Old lexical detector, same answers setup, as the comparison row.
run main_openai_lexical 2 --config configs/api_openai.yaml \
  --systems generic_rag paradigm_aware --conflict-detector lexical
# Table 2 / Figure 2(b): the four conflict policies.
for pol in silent_arbitration silent_blending always_disclose selective_disclosure; do
  run "policy_$pol" 3 --config configs/api_openai.yaml --systems paradigm_aware --policies "$pol"
done
# Table 3 ablations not already covered above (full = main paradigm_aware,
# no conflict check = no_conflict_check policy (was policy_silent_arbitration before 2026-11-07), merged index = main generic_rag).
run abl_noevidence 3 --config configs/api_openai.yaml --systems paradigm_aware --no-evidence-level
run abl_nobias     3 --config configs/api_openai.yaml --systems paradigm_aware --no-asr-biasing

wait
echo "Phase 9 runs written under $OUT/. Logs in $OUT/logs/."
