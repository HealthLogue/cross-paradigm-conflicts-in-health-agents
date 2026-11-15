#!/usr/bin/env bash
# Recompute the paper's tables from the committed transcripts and caches
# (results/RELEASE_MANIFEST.md). No API keys, no network, no model downloads.
# The output must match scripts/recompute_tables.expected exactly; every number
# in it is the one in docs/experiments/log_template.md and the paper.
set -euo pipefail
cd "$(dirname "$0")/.."
unset OPENAI_API_KEY ANTHROPIC_API_KEY
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1

run() {
  echo "== Every run's metrics.csv, recomputed from its transcripts"
  python -m src.recompute_metrics

  T=data/questions_test.jsonl
  G=results/phase9/main_openai_generic_rag/transcripts_generic_rag__selective_disclosure__llm__seed0.jsonl
  N=results/audit_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl
  D=results/final_test/dense_route_3seed/transcripts_paradigm_aware__selective_disclosure__llm__seed0.jsonl
  PG=results/posthoc_test/generic/transcripts_generic_rag__selective_disclosure__llm.jsonl
  PN=results/posthoc_test/nogate/transcripts_paradigm_aware__selective_disclosure__llm.jsonl
  PB=results/posthoc_test/B/transcripts_paradigm_aware__selective_disclosure__llm.jsonl
  PE=results/posthoc_test/nogate_noev/transcripts_paradigm_aware__selective_disclosure__llm__noevidence.jsonl

  echo; echo "== Paired McNemar tests (log: no gate main row, Tables 1ae, 1af, 1ag)"
  for pair in "no-gate:$N generic:$G" "no-gate:$N dense-gate:$D" \
              "post-hoc-dense-gate:$PB post-hoc-generic:$PG" \
              "post-hoc-no-gate:$PN post-hoc-generic:$PG" \
              "post-hoc-no-gate:$PN post-hoc-dense-gate:$PB" \
              "post-hoc-no-gate:$PN no-gate-before-fixes:$N" \
              "no-gate-full:$PN no-gate-no-evidence:$PE"; do
    a=${pair%% *}; b=${pair##* }
    echo "-- A=${a%%:*} B=${b%%:*}"
    python -m src.paired_tests "${a#*:}" "${b#*:}" --items "$T"
  done

  echo; echo "== Judge rule check on gold chunks (paper Table judgerules)"
  python -m src.validate_judge_rules --out /tmp/rule_violations.csv
  cmp -s /tmp/rule_violations.csv results/phase9_gold_judge/rule_violations.csv \
    && echo "rule_violations.csv matches the committed file" \
    || { echo "rule_violations.csv differs from the committed file"; exit 1; }

  echo; echo "== Human check of the judge, returned sheets only (log Table 1ah)"
  python -m src.human_agreement --labels data/labels

  echo; echo "== Gold evidence from retrieval to the judge, discordant items (log Table 1ah)"
  python -m src.judge_input_coverage --items "$T" generic="$PG" no_gate="$PN" \
    no_gate_no_evidence="$PE" dense_gate="$PB"
}

OUT=$(mktemp)
run | tee "$OUT"
diff -u scripts/recompute_tables.expected "$OUT" && echo && echo "Output matches scripts/recompute_tables.expected."
