#!/usr/bin/env bash
# The main three-system comparison: the paper's Table 1.
set -euo pipefail
cd "$(dirname "$0")/.."

python -m src.run_eval \
  --config configs/default.yaml \
  --systems no_retrieval generic_rag paradigm_aware \
  --policies selective_disclosure \
  --out results/main

echo
echo "Wrote results/main/metrics.csv -> paper Table 1"
