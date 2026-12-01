#!/usr/bin/env bash
# Development phase: everything except the holdout. Usage: bash scripts/run_development.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python}
$PY scripts/run.py controls
$PY scripts/run.py controls_bde
$PY scripts/run.py validate
$PY scripts/run.py B --part dev
$PY scripts/run.py D --part dev            # walk-forward on dev+valid (pre-holdout)
$PY scripts/run.py E --part dev
$PY scripts/run.py E --part valid
$PY scripts/run.py F --part dev            # dev + valid
