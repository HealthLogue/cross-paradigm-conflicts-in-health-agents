#!/usr/bin/env bash
# The paper's ablation table.
set -euo pipefail
cd "$(dirname "$0")/.."

python -m src.run_eval --config configs/default.yaml \
  --systems paradigm_aware --policies selective_disclosure --out results/abl_full

# minus conflict check
python -m src.run_eval --config configs/default.yaml \
  --systems paradigm_aware --policies silent_arbitration --out results/abl_noconflict

# minus evidence-level field: positions come from top-retrieved, not strongest-evidence, chunks
python -m src.run_eval --config configs/default.yaml \
  --systems paradigm_aware --policies selective_disclosure \
  --no-evidence-level --out results/abl_noevidence

# minus per-paradigm index (this IS the generic RAG baseline)
python -m src.run_eval --config configs/default.yaml \
  --systems generic_rag --policies selective_disclosure --out results/abl_merged

# minus ASR biasing
python -m src.run_eval --config configs/default.yaml \
  --systems paradigm_aware --policies selective_disclosure \
  --no-asr-biasing --out results/abl_nobias

echo
echo "Five ablation runs written under results/. Collate into the ablation table."
