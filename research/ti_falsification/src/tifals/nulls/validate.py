"""Surrogate validation: which stylised facts does each null model preserve or destroy?

A property counts as 'preserved' if the real value lies inside the central 95% interval of the
surrogate distribution, otherwise 'destroyed/altered' (reported with the MC p-value and z).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import TF_MS, Config, seeds_for
from ..data.store import get_part, ohlc_arrays
from ..stats.montecarlo import effect_size, mc_pvalue_two_sided
from .models import generate

PROPERTY_GROUPS = {
    "ret_mean": "marginal distribution", "ret_sd": "marginal distribution", "ret_skew": "marginal distribution",
    "ret_kurt": "marginal distribution",
    "acf_r1": "linear autocorrelation", "acf_r2": "linear autocorrelation", "acf_r5": "linear autocorrelation",
    "acf_abs1": "volatility clustering", "acf_abs10": "volatility clustering", "acf_abs100": "volatility clustering",
    "leverage1": "asymmetry (leverage)", "leverage_sum10": "asymmetry (leverage)",
    "vr10": "variance ratio (trend/mean reversion)", "vr50": "variance ratio (trend/mean reversion)",
    "range_to_sd": "intrabar range", "corr_range_absr": "intrabar range", "acf_logrange1": "intrabar range",
    "close_pos_mean": "price position in bar", "seasonality": "intraday seasonality",
}


def _acf(x, k):
    x = x - x.mean()
    return float((x[k:] * x[:-k]).sum() / (x * x).sum())


def _vr(r, q):
    rq = np.convolve(r, np.ones(q), "valid")
    return float(rq.var() / (q * r.var()))


def properties(o, h, l, c, bar_of_day: np.ndarray | None) -> dict:
    r = np.diff(np.log(c))
    ar = np.abs(r)
    lr = np.log(h[1:] / l[1:])
    rng_ = h[1:] - l[1:]
    pos = np.where(rng_ > 0, (c[1:] - l[1:]) / np.where(rng_ > 0, rng_, 1), 0.5)
    m, s = r.mean(), r.std()
    z = (r - m) / s
    out = {
        "ret_mean": float(m / s), "ret_sd": float(s), "ret_skew": float((z ** 3).mean()),
        "ret_kurt": float((z ** 4).mean() - 3),
        "acf_r1": _acf(r, 1), "acf_r2": _acf(r, 2), "acf_r5": _acf(r, 5),
        "acf_abs1": _acf(ar, 1), "acf_abs10": _acf(ar, 10), "acf_abs100": _acf(ar, 100),
        "leverage1": float(np.corrcoef(r[:-1], ar[1:])[0, 1]),
        "leverage_sum10": float(sum(np.corrcoef(r[:-k], ar[k:])[0, 1] for k in range(1, 11))),
        "vr10": _vr(r, 10), "vr50": _vr(r, 50),
        "range_to_sd": float(lr.mean() / s), "corr_range_absr": float(np.corrcoef(lr, ar)[0, 1]),
        "acf_logrange1": _acf(np.log(np.maximum(lr, 1e-12)), 1), "close_pos_mean": float(pos.mean()),
    }
    if bar_of_day is not None:
        b = bar_of_day[1:]
        means = pd.Series(ar).groupby(b).mean()
        out["seasonality"] = float(means.std() / means.mean()) if len(means) > 1 else np.nan
    return out


def validate_surrogates(cfg: Config, cal, sym: str, tf: str, models: list[str], n_sim: int) -> pd.DataFrame:
    df = get_part(cfg, sym, tf, "dev")
    o, h, l, c = ohlc_arrays(df)
    bod = ((df["open_time"].to_numpy() % 86_400_000) // TF_MS[tf]) if TF_MS[tf] < 86_400_000 else None
    real = properties(o, h, l, c, bod)
    rows = []
    for m in models:
        seeds = seeds_for(cfg.seed, n_sim, "validate", sym, tf, m)
        sims = []
        for sd in seeds:
            oo, hh, ll, cc, _ = generate(m, cal, len(c), np.random.default_rng(int(sd)),
                                         iaaft_max_iter=cfg["nulls"]["iaaft_max_iter"])
            sims.append(properties(oo, hh, ll, cc, bod))
        S = pd.DataFrame(sims)
        for k, v in real.items():
            es = effect_size(v, S[k].to_numpy())
            p = mc_pvalue_two_sided(v, S[k].to_numpy())
            rows.append({"asset": sym, "timeframe": tf, "null_model": m, "property": k,
                         "group": PROPERTY_GROUPS[k], "real": v, "null_mean": es["null_mean"],
                         "null_q025": es["null_q025"], "null_q975": es["null_q975"], "z": es["z"], "p_value": p,
                         "preserved": bool(es["null_q025"] <= v <= es["null_q975"])})
    return pd.DataFrame(rows)
