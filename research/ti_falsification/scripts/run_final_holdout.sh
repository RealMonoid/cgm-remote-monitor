#!/usr/bin/env bash
# Final, frozen run on the untouched holdout (2025-01-01 .. last complete candle).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python}
export TIFALS_UNLOCK_HOLDOUT=1
$PY scripts/run.py A --part holdout
$PY scripts/run.py B --part holdout
$PY scripts/run.py D --part holdout
$PY scripts/run.py E --part holdout
$PY scripts/run.py F --part holdout
