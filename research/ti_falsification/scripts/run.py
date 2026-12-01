#!/usr/bin/env python
"""Command line entry point for all stages of the study.

Examples
  python scripts/run.py preregister
  python scripts/run.py A --part dev
  TIFALS_UNLOCK_HOLDOUT=1 python scripts/run.py A --part holdout
  python scripts/run.py report
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tifals.config import load_config, setup_logging  # noqa: E402


def all_series(cfg, timeframes=None):
    return [(s, tf) for s in cfg["data"]["assets"] for tf in (timeframes or cfg["data"]["timeframes"])]


def stage_preregister(cfg, args):
    from tifals.indicators.core import indicator_params
    from tifals.indicators.stats_vector import HIST_SPECS, stat_meta, stat_names
    from tifals.nulls.models import MODEL_DESCRIPTIONS
    names = stat_names(indicator_params(cfg), cfg["events"])
    try:
        commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        commit = None
    doc = {
        "config_sha256": cfg.hash(), "code_commit_at_registration": commit,
        "config": cfg.raw, "null_models": MODEL_DESCRIPTIONS,
        "statistics": [{"name": n} | stat_meta(n) for n in names],
        "value_histograms": HIST_SPECS,
        "decision_rules": {
            "rejection": "BH q < alpha within (segment, null model) family; strict: BY q < alpha",
            "categories": {
                "no_reliable_deviation": "no null model rejected and MDE <= margin for the advanced nulls",
                "insufficient_power": "no null model rejected but MDE > margin for all advanced nulls",
                "only_vs_simple_nulls": "rejected by M0 and/or M1 only",
                "partial_vs_advanced_nulls": "rejected by some but not all of M2_L100, M3, M4, M5",
                "robust_vs_advanced_nulls": "rejected by all advanced nulls with the same sign",
                "strict_robust": "robust + BY-significant for all advanced nulls + replicated in the holdout (p<alpha, same sign)",
                "predictive_value": "Experiment B/D: Clark-West p (BH) < alpha for benchmark+indicator vs benchmark in walk-forward AND holdout",
                "economic_value": "Experiment E: net (base costs) timing alpha > 0 with MC p < alpha vs null surrogates in holdout",
            },
        },
        "holdout": "data from splits.valid_end on are only readable with TIFALS_UNLOCK_HOLDOUT=1 (final frozen run)",
    }
    out = cfg.path("results") / "preregistration.json"
    out.write_text(json.dumps(doc, indent=2, default=str))
    print(f"wrote {out} ({len(names)} statistics)")


def stage_A(cfg, args):
    from tifals.experiments import exp_a
    series = all_series(cfg, args.timeframes)
    exp_a.run(cfg, args.part, series)
    res, dres = exp_a.analyze(cfg, args.part, series)
    out = cfg.path("results") / "experiment_A"
    out.mkdir(parents=True, exist_ok=True)
    res.to_parquet(out / f"A_stats_{args.part}.parquet", index=False)
    res.to_csv(out / f"A_stats_{args.part}.csv", index=False)
    dres.to_csv(out / f"A_distances_{args.part}.csv", index=False)


def stage_validate(cfg, args):
    from tifals.experiments.engine import get_calibration
    from tifals.nulls.validate import validate_surrogates
    import pandas as pd
    rows = []
    for sym, tf in all_series(cfg, args.timeframes):
        cal = get_calibration(cfg, sym, tf)
        n = {"5m": 30, "15m": 50}.get(tf, 200)
        rows.append(validate_surrogates(cfg, cal, sym, tf, cfg["nulls"]["models"], n))
    out = cfg.path("results") / "surrogate_validation"
    out.mkdir(parents=True, exist_ok=True)
    df = pd.concat(rows, ignore_index=True)
    df.to_csv(out / "surrogate_validation.csv", index=False)
    cal_rows = []
    for sym, tf in all_series(cfg, args.timeframes):
        cal = get_calibration(cfg, sym, tf)
        for name, p in (("M3", cal.garch), ("M4", cal.gjr)):
            cal_rows.append({"asset": sym, "timeframe": tf, "model": name, "n_train": int(cal.r.size)} | p)
    pd.DataFrame(cal_rows).to_csv(out / "garch_calibration.csv", index=False)


def stage_controls(cfg, args):
    from tifals.experiments import exp_a
    from tifals.experiments.controls import build_controls
    syms = build_controls(cfg)
    series = [(s, "1h") for s in syms]
    exp_a.run(cfg, "dev", series, exp="A_controls", n_sim=cfg["controls"]["n_sim"], n_boot=100)
    res, dres = exp_a.analyze(cfg, "dev", series, exp="A_controls")
    out = cfg.path("results") / "controls"
    out.mkdir(parents=True, exist_ok=True)
    res.to_csv(out / "A_controls_stats.csv", index=False)
    dres.to_csv(out / "A_controls_distances.csv", index=False)


def stage_controls_bde(cfg, args):
    from tifals.experiments import stages
    from tifals.experiments.controls import build_controls
    series = [(s, "1h") for s in build_controls(cfg)]
    stages.stage_b(cfg, series, "dev", tag="controls")
    stages.stage_d(cfg, series, "walkforward", tag="controls")
    cfg.raw["economic"]["n_sim_null"] = 200
    stages.stage_e(cfg, series, "dev", tag="controls")


def stage_B(cfg, args):
    from tifals.experiments import stages
    stages.stage_b(cfg, all_series(cfg, args.timeframes), args.part,
                   cfg["predictive"]["mi_null_counts"] if args.part == "dev" else None)


def stage_D(cfg, args):
    from tifals.experiments import stages
    stages.stage_d(cfg, all_series(cfg, args.timeframes), "holdout" if args.part == "holdout" else "walkforward")


def stage_E(cfg, args):
    from tifals.experiments import stages
    stages.stage_e(cfg, all_series(cfg, args.timeframes), args.part)


def stage_F(cfg, args):
    from tifals.experiments import stages
    parts = ["holdout"] if args.part == "holdout" else ["dev", "valid"]
    stages.stage_f(cfg, all_series(cfg, args.timeframes), parts, cfg["nulladj"]["n_null_paths"])


def stage_report(cfg, args):
    from tifals.report.build import build_report
    build_report(cfg)


STAGES = {"preregister": stage_preregister, "A": stage_A, "validate": stage_validate, "controls": stage_controls,
          "controls_bde": stage_controls_bde, "B": stage_B, "D": stage_D, "E": stage_E, "F": stage_F,
          "report": stage_report}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=sorted(STAGES))
    ap.add_argument("--config", default=None)
    ap.add_argument("--part", default="dev", choices=["dev", "valid", "holdout"])
    ap.add_argument("--timeframes", nargs="*", default=None)
    ap.add_argument("--set", nargs="*", default=[], help="config overrides key.sub=value")
    args = ap.parse_args()
    cfg = load_config(args.config, args.set)
    setup_logging(cfg, f"stage_{args.stage}")
    STAGES[args.stage](cfg, args)


if __name__ == "__main__":
    main()
