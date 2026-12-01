#!/usr/bin/env python
"""Record the frozen code/config state in the pre-registration before the holdout is unlocked."""
import datetime
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tifals.config import load_config  # noqa: E402

cfg = load_config()
commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
dirty = subprocess.check_output(["git", "status", "--porcelain", "src", "config", "scripts"], cwd=ROOT, text=True).strip()
if dirty:
    sys.exit(f"refusing to freeze: uncommitted changes in src/config/scripts:\n{dirty}")
p = ROOT / "results" / "preregistration.json"
d = json.loads(p.read_text())
d["holdout_unlock"] = {
    "timestamp_utc": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
    "frozen_code_commit": commit,
    "config_sha256": cfg.hash(),
    "statement": "All analysis code, configuration and decision rules were frozen at this commit before any holdout "
                 "data were read. The holdout is evaluated exactly once with scripts/run_final_holdout.sh.",
}
p.write_text(json.dumps(d, indent=2, default=str))
print(json.dumps(d["holdout_unlock"], indent=2))
