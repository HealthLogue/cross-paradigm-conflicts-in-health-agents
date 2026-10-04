#!/usr/bin/env bash
# One-time setup. Creates the venv, installs deps, builds the seed data.
set -euo pipefail
cd "$(dirname "$0")/.."

# Needs Python 3.10+. If your default python3 is older, run:
#   PYTHON=python3.12 bash scripts/setup.sh
"${PYTHON:-python3}" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

python -m src.build_corpus --out data/corpus.jsonl
python -m src.build_evalset --out data/questions.jsonl

echo
echo "Setup done. Next: bash scripts/run_baseline.sh"
