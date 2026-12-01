#!/usr/bin/env bash
# Final, frozen run on the untouched holdout (2025-01-01 .. last complete candle before the cutoff).
# Run scripts/freeze_for_holdout.py first: it records the frozen commit in results/preregistration.json.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python}
export TIFALS_UNLOCK_HOLDOUT=1
$PY scripts/run.py B --part holdout
$PY scripts/run.py D --part holdout
$PY scripts/run.py F --part holdout
$PY scripts/run.py E --part holdout
$PY scripts/run.py A --part holdout
