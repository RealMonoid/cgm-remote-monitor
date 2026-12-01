"""Experiment A - existence of statistical structure (real vs. null-model indicator statistics).

For each series, segment and null model the pre-registered statistic vector is computed on the
real segment and on N surrogates generated under identical conditions (same length, same starting
close/variance, same warm-up). Inference:
  * two-sided Monte-Carlo p-values, standardised effect size z, empirical percentile
  * 95% moving-block-bootstrap CI of z (sampling uncertainty of the real statistic;
    block length max(100, 2% of n) preserves the local dependence of overlapping windows)
  * W1 / KS / JSD distances of ten indicator value distributions (MC test vs. leave-one-out mixture)
  * BH and BY q-values per (segment, null model) family
  * minimal detectable effect (80% power, alpha 5%) vs. pre-specified equivalence margins
"""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from ..config import Config
from ..indicators.core import indicator_params
from ..indicators.stats_vector import HIST_SPECS, stat_meta, stat_names
from ..stats.montecarlo import (bh, bootstrap_ci, by, distance_tests, effect_size, mc_pvalue_two_sided,
                                mc_pvalue_two_sided_gpd)
from .engine import job_path, real_stats, run_jobs

log = logging.getLogger("tifals.expA")


def n_sim_for(cfg: Config, tf: str) -> int:
    nc = cfg["nulls"]
    return nc["n_sim_final_small"] if tf in nc["n_sim_final_small_timeframes"] else nc["n_sim"]


def build_jobs(cfg: Config, part: str, series: list[tuple[str, str]], models: list[str] | None = None,
               n_sim: int | None = None, n_boot: int | None = None) -> list[dict]:
    models = models or cfg["nulls"]["models"]
    jobs = []
    for sym, tf in series:
        ns = n_sim or n_sim_for(cfg, tf)
        for m in models:
            jobs.append({"sym": sym, "tf": tf, "part": part, "model": m, "n_sim": ns})
        jobs.append({"sym": sym, "tf": tf, "part": part, "model": "BOOT", "n_sim": n_boot or cfg["nulls"]["n_boot"]})
    return jobs


def run(cfg: Config, part: str, series: list[tuple[str, str]], exp: str = "A", **kw) -> None:
    run_jobs(cfg, exp, build_jobs(cfg, part, series, **kw))


def analyze(cfg: Config, part: str, series: list[tuple[str, str]], exp: str = "A",
            models: list[str] | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    models = models or cfg["nulls"]["models"]
    p = indicator_params(cfg)
    names = stat_names(p, cfg["events"])
    metas = [stat_meta(n) for n in names]
    zpow = cfg["stats"]["power_z"]
    rows, drows = [], []
    for sym, tf in series:
        rv, rh = real_stats(cfg, sym, tf, part)
        bz = np.load(job_path(cfg, exp, sym, tf, part, "BOOT"))
        boot = bz["vals"]
        for m in models:
            z = np.load(job_path(cfg, exp, sym, tf, part, m))
            V, H = z["vals"], z["hists"]
            for j, name in enumerate(names):
                null = V[:, j]
                es = effect_size(rv[j], null)
                pv_emp = mc_pvalue_two_sided(rv[j], null)
                pv = mc_pvalue_two_sided_gpd(rv[j], null)
                zb = (boot[:, j] - es["null_mean"]) / es["null_sd"] if es["null_sd"] and es["null_sd"] > 0 else np.full(boot.shape[0], np.nan)
                lo, hi = bootstrap_ci(zb)
                slo, shi = bootstrap_ci(boot[:, j])
                meta = metas[j]
                if meta["margin_type"] == "rel":
                    mde = zpow * es["null_sd"] / abs(es["null_mean"]) if es["null_mean"] else np.inf
                    dev = rv[j] / es["null_mean"] - 1 if es["null_mean"] else np.nan
                else:
                    mde = zpow * es["null_sd"]
                    dev = rv[j] - es["null_mean"]
                rows.append({"asset": sym, "timeframe": tf, "part": part, "null_model": m,
                             "indicator": meta["family"], "signal": name, "kind": meta["kind"],
                             "observed": rv[j], "obs_ci_lo": slo, "obs_ci_hi": shi,
                             "null_mean": es["null_mean"], "null_sd": es["null_sd"],
                             "null_q025": es["null_q025"], "null_q975": es["null_q975"],
                             "effect_z": es["z"], "z_ci_lo": lo, "z_ci_hi": hi, "percentile": es["percentile"],
                             "deviation": dev, "deviation_type": meta["margin_type"], "margin": meta["margin"],
                             "mde": mde, "underpowered": bool(mde > meta["margin"]),
                             "p_value": pv, "p_value_empirical": pv_emp, "n_sim": int(null.size), "n_nan_null": int(np.isnan(null).sum())})
            for k, (hname, (lo_, hi_)) in enumerate(HIST_SPECS.items()):
                d = distance_tests(rh[k], H[:, k, :].astype(float), (hi_ - lo_) / H.shape[-1])
                for dist, res in d.items():
                    drows.append({"asset": sym, "timeframe": tf, "part": part, "null_model": m,
                                  "indicator": _hist_family(hname), "signal": f"dist_{hname}", "distance": dist,
                                  "observed": res["obs"], "null_median": res["null_median"], "ratio": res["ratio"],
                                  "effect_z": res["z"], "p_value": res["p"], "n_sim": int(H.shape[0])})
    res = pd.DataFrame(rows)
    dres = pd.DataFrame(drows)
    # FDR control per (segment, null model) family; statistics and distribution distances pooled
    res["test_family"] = res["part"] + "|" + res["null_model"]
    dres["test_family"] = dres["part"] + "|" + dres["null_model"]
    allp = pd.concat([res[["test_family", "p_value"]].assign(src="s", idx=res.index),
                      dres[["test_family", "p_value"]].assign(src="d", idx=dres.index)], ignore_index=True)
    allp["q_bh"] = np.nan
    allp["q_by"] = np.nan
    for fam, g in allp.groupby("test_family"):
        allp.loc[g.index, "q_bh"] = bh(g["p_value"].to_numpy())
        allp.loc[g.index, "q_by"] = by(g["p_value"].to_numpy())
    for src, df in (("s", res), ("d", dres)):
        a = allp[allp["src"] == src].set_index("idx")
        df["q_bh"] = a.loc[df.index, "q_bh"].to_numpy()
        df["q_by"] = a.loc[df.index, "q_by"].to_numpy()
    return res, dres


def _hist_family(h: str) -> str:
    return {"rsi": "RSI", "adx": "ADX", "di_diff": "ADX", "d20": "EMA", "d50": "EMA", "d200": "EMA",
            "pctb": "BB", "bw_n": "BB", "hist_n": "MACD", "macd_n": "MACD"}[h]


def classify(res_dev: pd.DataFrame, res_hold: pd.DataFrame | None, cfg: Config) -> pd.DataFrame:
    """Per (asset, timeframe, statistic): classification across the null-model hierarchy."""
    a = cfg["stats"]["alpha"]
    simple, adv = cfg["nulls"]["simple"], cfg["nulls"]["advanced"]
    out = []
    key = ["asset", "timeframe", "indicator", "signal", "kind"]
    hold = None
    if res_hold is not None:
        hold = res_hold.set_index(key + ["null_model"])
    for k, g in res_dev.groupby(key):
        g = g.set_index("null_model")
        rej = {m: bool(g.loc[m, "q_bh"] < a) if m in g.index else False for m in g.index}
        rej_by = {m: bool(g.loc[m, "q_by"] < a) for m in g.index}
        sgn = {m: np.sign(g.loc[m, "effect_z"]) for m in g.index}
        n_simple = sum(rej[m] for m in simple)
        adv_rej = [m for m in adv if rej.get(m)]
        same_sign_adv = len({sgn[m] for m in adv_rej}) <= 1
        repl = None
        if hold is not None and adv_rej:
            ok = []
            for m in adv_rej:
                hk = tuple(k) + (m,)
                if hk in hold.index:
                    h = hold.loc[hk]
                    ok.append(bool(h["p_value"] < a and np.sign(h["effect_z"]) == sgn[m]))
            repl = all(ok) if ok else None
        underpowered = bool(all(g.loc[m, "underpowered"] for m in adv if m in g.index))
        if len(adv_rej) == len(adv) and same_sign_adv:
            cat = "robust_vs_advanced_nulls"
        elif adv_rej:
            cat = "partial_vs_advanced_nulls"
        elif n_simple:
            cat = "only_vs_simple_nulls"
        elif underpowered:
            cat = "insufficient_power"
        else:
            cat = "no_reliable_deviation"
        out.append(dict(zip(key, k)) | {
            "category": cat, "rejected_models_bh": ",".join(m for m in g.index if rej[m]),
            "rejected_models_by": ",".join(m for m in g.index if rej_by[m]),
            "n_advanced_rejected": len(adv_rej), "holdout_replicated": repl,
            "strict_robust": bool(cat == "robust_vs_advanced_nulls" and all(rej_by.get(m, False) for m in adv) and repl is True),
            "z_M0": g.loc["M0", "effect_z"] if "M0" in g.index else np.nan,
            "z_M1": g.loc["M1", "effect_z"] if "M1" in g.index else np.nan,
            "z_M3": g.loc["M3", "effect_z"] if "M3" in g.index else np.nan,
            "z_M5": g.loc["M5", "effect_z"] if "M5" in g.index else np.nan,
            "min_abs_z_advanced": float(np.nanmin([abs(g.loc[m, "effect_z"]) for m in adv if m in g.index])),
        })
    return pd.DataFrame(out)
