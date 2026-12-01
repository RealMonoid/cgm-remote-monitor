"""Stage drivers for Experiments B, D, E and F (A lives in exp_a.py)."""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from ..config import Config, rng_for, seeds_for
from ..data.store import get_part, ohlc_arrays
from ..indicators.core import compute_indicators, indicator_params
from ..stats.info import mi_test
from ..stats.montecarlo import bh, effect_size, mc_pvalue_two_sided, mc_pvalue_upper
from . import exp_b, exp_d, exp_e, exp_f
from .engine import get_calibration, job_path, run_jobs, start_conditions
from .features import build_frame, discretize, frame_for, quantile_edges

log = logging.getLogger("tifals.stages")


def _out(cfg: Config, name: str):
    p = cfg.path("results") / name
    p.mkdir(parents=True, exist_ok=True)
    return p


# ----------------------------------------------------------------------------- B
def stage_b(cfg: Config, series, part: str, null_counts: dict | None = None, tag: str = ""):
    out = _out(cfg, "experiment_B" if not tag else tag)
    conds, mis, nulls = [], [], []
    for sym, tf in series:
        log.info("B %s %s %s", sym, tf, part)
        train = frame_for(cfg, sym, tf, "dev")
        E = exp_b.discretizers(train, cfg["predictive"]["mi_bins"], cfg["predictive"]["horizons"])
        df = train if part == "dev" else frame_for(cfg, sym, tf, part)
        meta = {"asset": sym, "timeframe": tf, "part": part}
        conds.append(exp_b.conditional_table(df, cfg["predictive"]["horizons"], meta))
        mis.append(exp_b.mi_table(cfg, df, E, meta, (sym, tf, part)))
        # MI that arises under null models (same discretisation, no CMI) - "illusion" of predictability
        n_null = (null_counts or {}).get(tf, 0)
        if n_null and part == "dev":
            cal = get_calibration(cfg, sym, tf)
            p = indicator_params(cfg)
            from ..nulls.models import generate
            cfg_small = _cfg_with(cfg, {"predictive": {"mi_shifts": 50}})
            for model in ("M1", "M3"):
                for i, sd in enumerate(seeds_for(cfg.seed, n_null, "B_null", sym, tf, model)):
                    o, h, l, c, _ = generate(model, cal, len(train) + p["warmup"], np.random.default_rng(int(sd)),
                                             iaaft_max_iter=cfg["nulls"]["iaaft_max_iter"])
                    fr = build_frame(o, h, l, c, p, cfg["events"], cfg["predictive"]["horizons"])
                    t = exp_b.mi_table(cfg_small, fr, E, meta | {"null_model": model, "sim": i},
                                       (sym, tf, part, model, i), with_cmi=False)
                    nulls.append(t)
    pd.concat(conds).to_csv(out / f"B_conditional_{part}{tag}.csv", index=False)
    pd.concat(mis).to_csv(out / f"B_mi_{part}{tag}.csv", index=False)
    if nulls:
        pd.concat(nulls).to_parquet(out / f"B_mi_under_null_{part}.parquet", index=False)


def _cfg_with(cfg: Config, upd: dict) -> Config:
    import copy
    from ..config import _deep_update
    return Config(_deep_update(copy.deepcopy(cfg.raw), upd))


# ----------------------------------------------------------------------------- D
def stage_d(cfg: Config, series, mode: str, tag: str = ""):
    out = _out(cfg, "experiment_D" if not tag else tag)
    res, folds = [], []
    for sym, tf in series:
        log.info("D %s %s %s", sym, tf, mode)
        base = "all" if mode == "holdout" else "pre_holdout"
        if sym.startswith("CTRL"):
            base = "all"
        seg = get_part(cfg, sym, tf, base)
        o, h, l, c = ohlc_arrays(seg)
        df = build_frame(o, h, l, c, indicator_params(cfg), cfg["events"], cfg["predictive"]["horizons"],
                         times=seg["time"].to_numpy())
        if mode == "walkforward" and not sym.startswith("CTRL"):
            # targets of the last pre-holdout rows must not peek into the holdout: already ensured since
            # the pre_holdout segment ends at the holdout start
            pass
        r, f = exp_d.run_series(cfg, df, sym, tf, mode)
        res.append(r)
        folds.append(f)
    R = pd.concat(res, ignore_index=True)
    R["q_bh"] = bh(R["p_value"].to_numpy())
    R.to_csv(out / f"D_{mode}{tag}.csv", index=False)
    pd.concat(folds, ignore_index=True).to_csv(out / f"D_folds_{mode}{tag}.csv", index=False)


# ----------------------------------------------------------------------------- E
E_NULLS = ["M1", "M2_L100", "M3"]


def stage_e(cfg: Config, series, part: str, run_nulls: bool = True, tag: str = ""):
    out = _out(cfg, "experiment_E" if not tag else tag)
    p = indicator_params(cfg)
    n_null = cfg["economic"]["n_sim_null"]
    if run_nulls:
        jobs = [{"sym": s, "tf": tf, "part": part, "model": m, "n_sim": n_null} for s, tf in series for m in E_NULLS]
        run_jobs(cfg, "E", jobs, kind="E")
    rows = []
    for sym, tf in series:
        seg = get_part(cfg, sym, tf, part)
        cm = cfg["economic"]["sol_spread_mult"] if sym.startswith("SOL") else 1.0
        # warm-up: indicators are computed on the segment with its own warm-up (identical to surrogates)
        res, _ = exp_e.evaluate_rules(*ohlc_arrays(seg), p, tf, cfg["economic"]["cost_scenarios"], p["warmup"], cm,
                                      return_paths=True)
        nullv = {}
        if run_nulls:
            for m in E_NULLS:
                nullv[m] = np.load(job_path(cfg, "E", sym, tf, part, m))["vals"]
        for rule, met in res.items():
            row = {"asset": sym, "timeframe": tf, "part": part, "rule": rule} | met
            if rule != "BUY_HOLD" and run_nulls:
                for m in E_NULLS:
                    for k, mname in enumerate(exp_e.E_METRICS):
                        if mname not in ("timing_alpha_ann", "sharpe_net_base", "sharpe_gross"):
                            continue
                        col = exp_e.RULES.index(rule) * len(exp_e.E_METRICS) + k
                        nv = nullv[m][:, col]
                        row[f"{mname}_null_{m}_mean"] = float(np.nanmean(nv))
                        row[f"{mname}_null_{m}_q95"] = float(np.nanquantile(nv, 0.95))
                        row[f"{mname}_p_{m}"] = mc_pvalue_upper(met[mname], nv)
            rows.append(row)
    pd.DataFrame(rows).to_csv(out / f"E_{part}{tag}.csv", index=False)


# ----------------------------------------------------------------------------- F
def stage_f(cfg: Config, series, parts: list[str], n_null_paths: dict, do_oos: bool = True):
    out = _out(cfg, "experiment_F")
    p = indicator_params(cfg)
    nc = cfg["nulladj"]
    W = nc["window"]
    ep_rows, mi_rows, oos_rows, strat_rows = [], [], [], []
    for sym, tf in series:
        log.info("F %s %s %s", sym, tf, parts)
        cal = get_calibration(cfg, sym, tf)
        rng = rng_for(cfg.seed, "F_ref", sym, tf)
        n_paths = 4
        ref = exp_f.NullReference(cal, p, W, n_paths, max(20000, nc["sim_bars"] // n_paths), nc["vol_state_bins"], rng,
                                  model=nc["null_model"])
        base = "all" if "holdout" in parts else "pre_holdout"
        full = exp_f.frame_with_diagnostics(cfg, sym, tf, base, ref)
        tt = pd.to_datetime(full["time"], utc=True)
        for part in parts:
            seg = get_part(cfg, sym, tf, part)
            m = ((tt >= seg["time"].iloc[0]) & (tt <= seg["time"].iloc[-1])).to_numpy()
            fr = full[m].reset_index(drop=True)
            # null-test paths of the same length: sampling distribution of the episode statistics under H0
            nn = n_null_paths.get(tf, 50)
            null_ep = {f: [] for f in exp_f.FAMILIES}
            for sd in seeds_for(cfg.seed, nn, "F_nulltest", sym, tf, part):
                from ..nulls.models import generate
                o, h, l, c, _ = generate(nc["null_model"], cal, len(fr) + p["warmup"], np.random.default_rng(int(sd)))
                ind = compute_indicators(o, h, l, c, p)
                D = exp_f.diagnostics(ind, c, ref, W).iloc[p["warmup"]:]
                for f in exp_f.FAMILIES:
                    null_ep[f].append(exp_f.episode_stats(D[f"Z_{f}"].to_numpy(), D[f"P_{f}"].to_numpy(), W, nc["z_flag"]))
            for f in exp_f.FAMILIES:
                real = exp_f.episode_stats(fr[f"Z_{f}"].to_numpy(), fr[f"P_{f}"].to_numpy(), W, nc["z_flag"])
                N = pd.DataFrame(null_ep[f])
                for k, v in real.items():
                    if k in ("n", "n_windows"):
                        continue
                    es = effect_size(v, N[k].to_numpy())
                    ep_rows.append({"asset": sym, "timeframe": tf, "part": part, "indicator": f, "statistic": k,
                                    "observed": v, "null_mean": es["null_mean"], "null_q025": es["null_q025"],
                                    "null_q975": es["null_q975"], "effect_z": es["z"],
                                    "p_value": mc_pvalue_two_sided(v, N[k].to_numpy()), "n_null_paths": nn})
            # information content: diagnostic Z vs classical window statistic S vs raw indicator
            if part in ("dev", "holdout"):
                rng_mi = rng_for(cfg.seed, "F_mi", sym, tf, part)
                trainF = full[(tt < pd.Timestamp(cfg["splits"]["dev_end"], tz="UTC")).to_numpy()]
                n = len(fr)
                for h_ in (1, 5, 20):
                    for tgt in ("sign", "ret", "rv"):
                        col = f"y_{tgt}_{h_}"
                        if tgt == "sign":
                            Y = np.where(fr[col].isna(), -1, fr[col].fillna(0)).astype(np.int64)
                        else:
                            Y = discretize(fr[col].to_numpy(), quantile_edges(trainF[col].to_numpy(), 5))
                        for f in exp_f.FAMILIES:
                            for var in (f"Z_{f}", f"S_{f}", exp_f.RAW_COUNTERPART[f]):
                                X = discretize(fr[var].to_numpy(), quantile_edges(trainF[var].to_numpy(), 5))
                                r = mi_test(X, Y, 100, rng_mi, int(min(2000, n // 4)))
                                mi_rows.append({"asset": sym, "timeframe": tf, "part": part, "indicator": f,
                                                "variable": "Z (null-adjusted)" if var.startswith("Z_") else (
                                                    "S (window statistic)" if var.startswith("S_") else "raw indicator"),
                                                "target": tgt, "horizon": h_, "mi_bits": r["mi"],
                                                "mi_corrected": r["mi_corr"], "p_value": r["p"]})
            # strategy filter
            ohlc = ohlc_arrays(seg)
            ind = compute_indicators(*ohlc, p)
            D = exp_f.diagnostics(ind, ohlc[3], ref, W)
            filters = exp_f.filter_masks({f: D[f"Z_{f}"].to_numpy() for f in exp_f.FAMILIES})
            cm = cfg["economic"]["sol_spread_mult"] if sym.startswith("SOL") else 1.0
            res = exp_e.evaluate_rules(*ohlc, p, tf, cfg["economic"]["cost_scenarios"], p["warmup"] + W, cm, filters=filters)
            for rule, met in res.items():
                strat_rows.append({"asset": sym, "timeframe": tf, "part": part, "rule": rule} | met)
        if do_oos:
            fams = exp_f.FAMILIES

            def sets_fn(groups):
                s = {"B0": [], "BENCH": groups["BENCH"]}
                for f in fams:
                    s[f"BENCH+S_{f}"] = groups["BENCH"] + [f"S_{f}"]
                    s[f"BENCH+Z_{f}"] = groups["BENCH"] + [f"Z_{f}"]
                    s[f"BENCH+IND_{f}"] = groups["BENCH"] + groups[f]
                    s[f"BENCH+IND_{f}+Z_{f}"] = groups["BENCH"] + groups[f] + [f"Z_{f}"]
                return s
            comps = []
            for f in fams:
                comps += [(f"Z_{f}", "BENCH", f"BENCH+Z_{f}"), (f"S_{f}", "BENCH", f"BENCH+S_{f}"),
                          (f"IND_{f}", "BENCH", f"BENCH+IND_{f}"), (f"Z|IND_{f}", f"BENCH+IND_{f}", f"BENCH+IND_{f}+Z_{f}")]
            extra = {f"S_{f}": [f"S_{f}"] for f in fams} | {f"Z_{f}": [f"Z_{f}"] for f in fams}
            # holdout run: train on all pre-holdout rows, test on the holdout; otherwise walk-forward on
            # the pre-holdout frame (whose targets end at the holdout boundary)
            mode = "holdout" if "holdout" in parts else "walkforward"
            if True:
                r, _ = exp_d.run_series(cfg, full, sym, tf, mode, extra=extra, sets_override=sets_fn,
                                        comps_override=comps, targets=("ret", "sign", "rv"))
                oos_rows.append(r)
    tag = "_".join(parts)
    pd.DataFrame(ep_rows).to_csv(out / f"F_episodes_{tag}.csv", index=False)
    if mi_rows:
        pd.DataFrame(mi_rows).to_csv(out / f"F_mi_{tag}.csv", index=False)
    if oos_rows:
        R = pd.concat(oos_rows, ignore_index=True)
        R["q_bh"] = bh(R["p_value"].to_numpy())
        R.to_csv(out / f"F_oos_{tag}.csv", index=False)
    pd.DataFrame(strat_rows).to_csv(out / f"F_strategy_filter_{tag}.csv", index=False)
