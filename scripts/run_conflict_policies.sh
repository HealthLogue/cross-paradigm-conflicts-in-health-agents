#!/usr/bin/env bash
# Week 7: the four conflict-handling policies, the paper's Figure 2(b).
set -euo pipefail
cd "$(dirname "$0")/.."

python -m src.run_eval \
  --config configs/default.yaml \
  --systems paradigm_aware \
  --policies silent_arbitration silent_blending always_disclose selective_disclosure \
  --out results/policies

echo
echo "Wrote results/policies/metrics.csv"
echo "Plot silent_blending_rate and conflict_detection_f1 against disclosure_burden."
