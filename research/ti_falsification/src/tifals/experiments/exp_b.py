"""Experiment B - prognostic information content of indicator states.

1. Conditional expected return / direction / volatility given pre-defined indicator states
   (difference in means, HAC-Newey-West standard errors with lag = h for overlapping horizons).
2. Conditional return distribution: conditional quantiles in vs. out of state.
3. Mutual information I(X;Y) of discretised indicators with discretised targets, bias-corrected
   with circular-shift surrogates; same for the simple benchmark features.
4. Conditional mutual information I(X;Y|B) given the benchmark state B (circular-shift null):
   information the indicator carries beyond the benchmark.
Bin edges come from the training (dev) segment only.
"""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd
from numba import njit

from ..config import Config, rng_for
from ..stats.info import _cmi, cmi_shift_test, entropy_bits, mi_test
from .features import (BENCHMARK_FEATURES, DISCRETE_FEATURES, INDICATOR_FEATURES, discretize,
                       quantile_edges)

log = logging.getLogger("tifals.expB")

FEATURE_FAMILY = {f: fam for fam, fs in INDICATOR_FEATURES.items() for f in fs} | {f: "BENCH" for f in BENCHMARK_FEATURES}


def state_masks(df: pd.DataFrame) -> dict[str, tuple[str, np.ndarray]]:
    """Pre-defined indicator states / events (family, mask)."""
    d200, al = df["d200"].to_numpy(), df["ema_align"].to_numpy()
    rsi = df["rsi"].to_numpy()
    hist = df["hist_n"].to_numpy()
    macd = df["macd_n"].to_numpy()
    bb = df["bb_state"].to_numpy()
    reg = df["adx_regime"].to_numpy()

    def up(x, thr):
        e = np.zeros(x.size, bool)
        e[1:] = (x[1:] > thr) & (x[:-1] <= thr)
        return e

    def dn(x, thr):
        e = np.zeros(x.size, bool)
        e[1:] = (x[1:] < thr) & (x[:-1] >= thr)
        return e
    return {
        "EMA:close>EMA200": ("EMA", d200 > 0),
        "EMA:bull_alignment": ("EMA", al == 2),
        "EMA:bear_alignment": ("EMA", al == 0),
        "EMA:cross_up_EMA50": ("EMA", up(df["d50"].to_numpy(), 0.0)),
        "RSI:<30": ("RSI", rsi < 30),
        "RSI:>70": ("RSI", rsi > 70),
        "RSI:exit_<30": ("RSI", up(rsi, 30.0)),
        "RSI:exit_>70": ("RSI", dn(rsi, 70.0)),
        "MACD:hist>0": ("MACD", hist > 0),
        "MACD:signal_cross_up": ("MACD", up(hist, 0.0)),
        "MACD:signal_cross_down": ("MACD", dn(hist, 0.0)),
        "MACD:zero_cross_up": ("MACD", up(macd, 0.0)),
        "BB:close>upper": ("BB", bb == 2),
        "BB:close<lower": ("BB", bb == 0),
        "ADX:trend_up(>25,+DI>-DI)": ("ADX", reg == 3),
        "ADX:trend_down(>25,-DI>+DI)": ("ADX", reg == 2),
        "ADX:<20": ("ADX", reg == 0),
    }


@njit(cache=True)
def _hac_diff(y, d, lag):
    """OLS y = a + b d with Newey-West (Bartlett) SE. Returns (b, se, n1, n)."""
    n = 0
    for i in range(y.size):
        if not np.isnan(y[i]):
            n += 1
    yy = np.empty(n)
    dd = np.empty(n)
    k = 0
    for i in range(y.size):
        if not np.isnan(y[i]):
            yy[k] = y[i]
            dd[k] = d[i]
            k += 1
    n1 = dd.sum()
    if n1 < 2 or n1 > n - 2:
        return np.nan, np.nan, n1, n
    m1 = 0.0
    m0 = 0.0
    for i in range(n):
        if dd[i] > 0:
            m1 += yy[i]
        else:
            m0 += yy[i]
    m1 /= n1
    m0 /= (n - n1)
    b = m1 - m0
    a = m0
    dbar = n1 / n
    # influence function of b: (d - dbar) e / (n var(d))
    vd = dbar * (1 - dbar)
    u = np.empty(n)
    for i in range(n):
        e = yy[i] - a - b * dd[i]
        u[i] = (dd[i] - dbar) * e
    s = 0.0
    for i in range(n):
        s += u[i] * u[i]
    for L in range(1, lag + 1):
        w = 1.0 - L / (lag + 1.0)
        c = 0.0
        for i in range(L, n):
            c += u[i] * u[i - L]
        s += 2.0 * w * c
    se = np.sqrt(max(s, 0.0)) / (n * vd)
    return b, se, n1, n


def conditional_table(df: pd.DataFrame, horizons, meta: dict) -> pd.DataFrame:
    from scipy.stats import norm
    rows = []
    masks = state_masks(df)
    for name, (fam, m) in masks.items():
        d = m.astype(np.float64)
        for h in horizons:
            for tgt in ("ret", "sign", "rv"):
                y = df[f"y_{tgt}_{h}"].to_numpy(np.float64)
                b, se, n1, n = _hac_diff(y, d, max(1, h))
                t = b / se if se and se > 0 else np.nan
                row = meta | {"indicator": fam, "state": name, "horizon": h, "target": tgt, "n_state": int(n1),
                              "n": int(n), "diff_in_mean": b, "se_hac": se, "t_hac": t,
                              "p_value": float(2 * norm.sf(abs(t))) if np.isfinite(t) else np.nan}
                if tgt == "ret":
                    yy = y[np.isfinite(y)]
                    ins = y[(d > 0) & np.isfinite(y)]
                    if ins.size > 20:
                        for q in (0.1, 0.5, 0.9):
                            row[f"q{int(q * 100)}_in"] = float(np.quantile(ins, q))
                            row[f"q{int(q * 100)}_all"] = float(np.quantile(yy, q))
                if tgt == "sign":
                    row["p_up_state"] = float(np.nanmean(y[d > 0])) if n1 > 0 else np.nan
                    row["p_up_all"] = float(np.nanmean(y))
                rows.append(row)
    return pd.DataFrame(rows)


@njit(cache=True)
def _cmi_null(x, y, z, kx, ky, kz, members, bounds, n_perm, seed):
    """Local-permutation null of CMI: x permuted within each stratum of z (Fisher-Yates)."""
    np.random.seed(seed)
    out = np.empty(n_perm)
    xp = x.copy()
    tmp = members.copy()
    for b in range(n_perm):
        for s in range(kz):
            lo = bounds[s]
            hi = bounds[s + 1]
            for i in range(hi - 1, lo, -1):
                j = lo + np.random.randint(0, i - lo + 1)
                t = tmp[i]
                tmp[i] = tmp[j]
                tmp[j] = t
            for i in range(lo, hi):
                xp[members[i]] = x[tmp[i]]
        out[b] = _cmi(xp, y, z, kx, ky, kz)
    return out


def _cmi_test_fast(x, y, z, n_perm, seed):
    ok = (x >= 0) & (y >= 0) & (z >= 0)
    x, y, z = x[ok], y[ok], z[ok]
    kx, ky, kz = int(x.max()) + 1, int(y.max()) + 1, int(z.max()) + 1
    cmi = _cmi(x, y, z, kx, ky, kz)
    order = np.argsort(z, kind="stable")
    bounds = np.searchsorted(z[order], np.arange(kz + 1))
    null = _cmi_null(x, y, z, kx, ky, kz, order.astype(np.int64), bounds.astype(np.int64), n_perm, seed)
    return {"cmi": cmi, "cmi_null_mean": float(null.mean()), "cmi_corr": float(cmi - null.mean()),
            "p": float((1 + np.sum(null >= cmi)) / (n_perm + 1))}


def discretizers(train: pd.DataFrame, k: int, horizons) -> dict:
    """Bin edges for every feature and target, estimated on training rows only."""
    E = {}
    for f in [f for fs in INDICATOR_FEATURES.values() for f in fs] + BENCHMARK_FEATURES:
        if f in DISCRETE_FEATURES:
            E[f] = None
        else:
            E[f] = quantile_edges(train[f].to_numpy(), k)
    for h in horizons:
        for t in ("ret", "absret", "rv"):
            E[f"y_{t}_{h}"] = quantile_edges(train[f"y_{t}_{h}"].to_numpy(), k)
        E[f"y_sign_{h}"] = np.array([0.5])
    E["_z_cum20"] = quantile_edges(train["cum20"].to_numpy(), 3)
    E["_z_ret1"] = quantile_edges(train["ret1"].to_numpy(), 3)
    E["_z_rv20"] = quantile_edges(train["log_rv20"].to_numpy(), 5)
    E["_z_vr"] = quantile_edges(train["log_vol_ratio"].to_numpy(), 3)
    return E


def _disc(df, col, E):
    x = df[col].to_numpy()
    if E[col] is None:
        out = np.where(np.isfinite(x), x, -1).astype(np.int64)
        return out
    return discretize(x, E[col])


def mi_table(cfg: Config, df: pd.DataFrame, E: dict, meta: dict, seed_labels: tuple,
             with_cmi: bool = True) -> pd.DataFrame:
    pc = cfg["predictive"]
    horizons = pc["horizons"]
    rng = rng_for(cfg.seed, "B_mi", *seed_labels)
    n = len(df)
    min_shift = int(min(2000, n // 4))
    # benchmark strata B: direction/distribution targets -> past 20-bar return x last return x vol ratio
    #                      (27 strata); volatility targets -> past 20-bar realised vol x vol ratio (15)
    vr = discretize(df["log_vol_ratio"].to_numpy(), E["_z_vr"])
    zr = (discretize(df["cum20"].to_numpy(), E["_z_cum20"]) * 3 + discretize(df["ret1"].to_numpy(), E["_z_ret1"])) * 3 + vr
    zv = discretize(df["log_rv20"].to_numpy(), E["_z_rv20"]) * 3 + vr
    bad = (df["cum20"].isna() | df["ret1"].isna() | df["log_vol_ratio"].isna()).to_numpy()
    zr[bad] = -1
    bad = (df["log_rv20"].isna() | df["log_vol_ratio"].isna()).to_numpy()
    zv[bad] = -1
    feats = [f for fs in INDICATOR_FEATURES.values() for f in fs] + BENCHMARK_FEATURES
    X = {f: _disc(df, f, E) for f in feats}
    rows = []
    for h in horizons:
        for tgt in ("sign", "ret", "absret", "rv"):
            col = f"y_{tgt}_{h}"
            Y = _disc(df, col, E) if tgt != "sign" else np.where(df[col].isna(), -1, df[col].fillna(0)).astype(np.int64)
            hy = entropy_bits(Y)
            Z = zr if tgt in ("sign", "ret") else zv
            for f in feats:
                r = mi_test(X[f], Y, pc["mi_shifts"], rng, min_shift)
                row = meta | {"feature": f, "indicator": FEATURE_FAMILY[f], "target": tgt, "horizon": h,
                              "H_Y_bits": hy, "mi_bits": r["mi"], "mi_null_mean": r["mi_null_mean"],
                              "mi_corrected": r["mi_corr"], "mi_share_of_HY": r["mi_corr"] / hy if hy > 0 else np.nan,
                              "p_value": r["p"]}
                if with_cmi and FEATURE_FAMILY[f] != "BENCH":
                    c = cmi_shift_test(X[f], Y, Z, pc["cmi_perms"], rng, min_shift)
                    row |= {"cmi_bits": c["cmi"], "cmi_null_mean": c["cmi_null_mean"], "cmi_corrected": c["cmi_corr"],
                            "p_cmi": c["p"]}
                rows.append(row)
    return pd.DataFrame(rows)
