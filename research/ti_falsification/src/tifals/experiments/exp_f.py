"""Experiment F - null-model-adjusted ("diagnostic") indicator variants.

For each family a rolling window statistic S_t over the last W bars is defined (causal):
  EMA  : trend persistence      mean(sign(C - EMA20))               (signed, -1..1)
  RSI  : momentum level         mean(RSI - 50)                      (signed)
  MACD : choppiness             number of histogram sign changes    (unsigned; low = smooth trend)
  BB   : compression/expansion  mean(log bandwidth_n)               (unsigned)
  ADX  : trend strength         mean(ADX)                           (unsigned)
Reference null (pre-chosen): M3 GARCH(1,1)-t calibrated on the development data. Long simulated
paths give the conditional distribution of S given the current volatility state
V_t = log(RV20/RV100) (5 quantile bins) -> "comparable stochastic conditions".
Diagnostic indicator:
  Z_t   = (S_t - E_H0[S | V-bin]) / SD_H0[S | V-bin]
  pct_t = empirical percentile of S_t within the H0 distribution of its V-bin (non-Gaussian safe)
Only past data enter S_t and V_t; the reference distribution uses no real data beyond the
dev-calibrated model parameters.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from numba import njit

from ..indicators.core import compute_indicators
from ..nulls.models import generate

FAMILIES = ["EMA", "RSI", "MACD", "BB", "ADX"]


@njit(cache=True)
def _rolling_mean(x, w):
    out = np.full(x.size, np.nan)
    s = 0.0
    k = 0
    for i in range(x.size):
        v = x[i]
        if not np.isnan(v):
            s += v
            k += 1
        if i >= w:
            u = x[i - w]
            if not np.isnan(u):
                s -= u
                k -= 1
        if i >= w - 1 and k == w:
            out[i] = s / w
    return out


@njit(cache=True)
def _rolling_signchanges(x, w):
    n = x.size
    ch = np.zeros(n)
    for i in range(1, n):
        if not (np.isnan(x[i]) or np.isnan(x[i - 1])) and (x[i] > 0) != (x[i - 1] > 0):
            ch[i] = 1.0
    out = np.full(n, np.nan)
    s = 0.0
    for i in range(n):
        s += ch[i]
        if i >= w:
            s -= ch[i - w]
        if i >= w and not np.isnan(x[i - w]):
            out[i] = s
    return out


def window_stats(ind: dict, c: np.ndarray, W: int) -> dict[str, np.ndarray]:
    with np.errstate(invalid="ignore"):
        side = np.where(np.isnan(ind["ema20"]), np.nan, np.sign(c - ind["ema20"]))
        lbw = np.log(np.where(ind["bw_n"] > 0, ind["bw_n"], np.nan))
    return {"EMA": _rolling_mean(side, W), "RSI": _rolling_mean(ind["rsi"] - 50.0, W),
            "MACD": _rolling_signchanges(ind["hist_n"], W), "BB": _rolling_mean(lbw, W),
            "ADX": _rolling_mean(ind["adx"], W)}


def vol_state(r: np.ndarray) -> np.ndarray:
    r2 = r * r
    cs = np.cumsum(np.r_[0.0, r2])

    def rv(k):
        out = np.full(r.size, np.nan)
        out[k - 1:] = (cs[k:] - cs[:-k]) / k
        return out
    with np.errstate(divide="ignore", invalid="ignore"):
        return 0.5 * np.log(rv(20) / rv(100))


class NullReference:
    """Conditional H0 distribution of the window statistics given the volatility state."""

    def __init__(self, cal, p: dict, W: int, n_paths: int, path_len: int, nbins: int, rng, model: str = "M3"):
        S_all = {f: [] for f in FAMILIES}
        V_all = []
        for _ in range(n_paths):
            o, h, l, c, _ = generate(model, cal, path_len, rng)
            ind = compute_indicators(o, h, l, c, p)
            S = window_stats(ind, c, W)
            V = vol_state(ind["r"])
            sl = slice(p["warmup"] + W, None)
            for f in FAMILIES:
                S_all[f].append(S[f][sl])
            V_all.append(V[sl])
        V = np.concatenate(V_all)
        ok = np.isfinite(V)
        self.edges = np.quantile(V[ok], np.linspace(0, 1, nbins + 1)[1:-1])
        b = np.searchsorted(self.edges, V)
        self.ref = {}
        for f in FAMILIES:
            S = np.concatenate(S_all[f])
            self.ref[f] = []
            for k in range(nbins):
                m = ok & (b == k) & np.isfinite(S)
                x = np.sort(S[m])
                self.ref[f].append((x, float(x.mean()), float(x.std())))
        self.nbins = nbins

    def adjust(self, S: dict, V: np.ndarray) -> dict[str, tuple[np.ndarray, np.ndarray]]:
        b = np.searchsorted(self.edges, V)
        out = {}
        for f in FAMILIES:
            z = np.full(V.size, np.nan)
            pct = np.full(V.size, np.nan)
            for k in range(self.nbins):
                x, mu, sd = self.ref[f][k]
                m = (b == k) & np.isfinite(V) & np.isfinite(S[f])
                z[m] = (S[f][m] - mu) / sd if sd > 0 else 0.0
                lo = np.searchsorted(x, S[f][m], side="left")
                hi = np.searchsorted(x, S[f][m], side="right")
                pct[m] = (lo + hi) / (2.0 * x.size)
            out[f] = (z, pct)
        return out


def diagnostics(ind: dict, c: np.ndarray, ref: NullReference, W: int) -> pd.DataFrame:
    S = window_stats(ind, c, W)
    V = vol_state(ind["r"])
    adj = ref.adjust(S, V)
    d = {"V": V}
    for f in FAMILIES:
        d[f"S_{f}"] = S[f]
        d[f"Z_{f}"] = adj[f][0]
        d[f"P_{f}"] = adj[f][1]
    return pd.DataFrame(d)


def episode_stats(z: np.ndarray, pct: np.ndarray, W: int, thr: float) -> dict:
    """Frequency/persistence of unusual states and rolling multiple testing on non-overlapping windows."""
    from ..stats.montecarlo import bh, by
    ok = np.isfinite(z)
    zz = z[ok]
    flag = np.abs(zz) > thr
    runs = np.diff(np.r_[0, flag.astype(int), 0])
    starts, ends = np.where(runs == 1)[0], np.where(runs == -1)[0]
    lens = ends - starts
    pp = pct[ok][::W]                                # non-overlapping windows
    pv = np.clip(2 * np.minimum(pp, 1 - pp), 1.0 / (10 ** 6), 1.0)
    zz_w = zz[::W]

    def acf(x, k):
        x = x[np.isfinite(x)]
        if x.size <= k + 2:
            return np.nan
        x = x - x.mean()
        return float((x[k:] * x[:-k]).sum() / (x * x).sum())
    return {"n": int(zz.size), "mean_z": float(zz.mean()), "sd_z": float(zz.std()),
            "frac_abs_z_gt_thr": float(flag.mean()), "mean_episode_len": float(lens.mean()) if lens.size else 0.0,
            "acf_z_lagW": acf(zz, W), "acf_z_lag2W": acf(zz, 2 * W), "acf_nonoverlap_lag1": acf(zz_w, 1),
            "n_windows": int(pv.size), "n_bh_discoveries": int(np.sum(bh(pv) < 0.05)),
            "n_by_discoveries": int(np.sum(by(pv) < 0.05)), "frac_windows_p05": float(np.mean(pv < 0.05))}


def frame_with_diagnostics(cfg, sym: str, tf: str, base_part: str, ref: "NullReference") -> pd.DataFrame:
    """Feature frame (Experiment B/D layout) of a continuous segment plus S_*, Z_*, P_* columns."""
    from ..data.store import get_part, ohlc_arrays
    from ..indicators.core import indicator_params
    from .features import build_frame
    p = indicator_params(cfg)
    seg = get_part(cfg, sym, tf, base_part)
    o, h, l, c = ohlc_arrays(seg)
    fr = build_frame(o, h, l, c, p, cfg["events"], cfg["predictive"]["horizons"], times=seg["time"].to_numpy())
    ind = compute_indicators(o, h, l, c, p)
    D = diagnostics(ind, c, ref, cfg["nulladj"]["window"]).iloc[p["warmup"]:].reset_index(drop=True)
    return pd.concat([fr, D], axis=1)


RAW_COUNTERPART = {"EMA": "d20", "RSI": "rsi", "MACD": "hist_n", "BB": "log_bw", "ADX": "adx"}

# pre-defined strategy filters: trade the classical rule only when the diagnostic says the state is
# unusual in the direction the rule relies on
FILTER_RULES = {"EMA_CROSS": ("EMA", ">", 1.0), "MACD": ("MACD", "<", -1.0), "ADX_TREND": ("ADX", ">", 1.0),
                "RSI_MR": ("RSI", "<", -1.0), "BB_BREAKOUT": ("BB", "<", -1.0)}


def filter_masks(Z: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    out = {}
    for rule, (fam, op, thr) in FILTER_RULES.items():
        z = np.nan_to_num(Z[fam], nan=0.0)
        out[rule] = (z > thr) if op == ">" else (z < thr)
    return out
