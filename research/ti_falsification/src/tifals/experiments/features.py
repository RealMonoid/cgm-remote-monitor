"""Causal feature construction and forward targets for Experiments B, D, E and F.

Every feature at time t uses OHLC data up to and including bar t only. Targets look forward
(t+1 .. t+h). Binning edges and model parameters are always estimated on training rows only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import Config
from ..data.store import get_part, ohlc_arrays
from ..indicators.core import compute_indicators, indicator_params

# indicator feature groups (the compact representations under test)
INDICATOR_FEATURES = {
    "EMA": ["d20", "d50", "d200", "slope20", "ema_align"],
    "RSI": ["rsi", "rsi_state"],
    "MACD": ["hist_n", "macd_n", "hist_sign"],
    "BB": ["pctb", "log_bw", "bb_state"],
    "ADX": ["adx", "di_diff", "adx_regime"],
}
# simple benchmark built from past returns, cumulative returns and volatility
BENCHMARK_FEATURES = ["ret1", "cum5", "cum20", "cum50", "log_vol_ratio", "log_rv5", "log_rv20", "log_rv100"]
DISCRETE_FEATURES = {"ema_align": 3, "rsi_state": 3, "hist_sign": 2, "bb_state": 3, "adx_regime": 4}
TARGETS = ["ret", "sign", "absret", "rv"]


def _roll_sum(x: np.ndarray, k: int) -> np.ndarray:
    c = np.cumsum(np.r_[0.0, x])
    out = np.full(x.size, np.nan)
    out[k - 1:] = c[k:] - c[:-k]
    return out


def build_frame(o, h, l, c, p: dict, ev: dict, horizons: list[int], times=None, n_rich_lags: int = 50) -> pd.DataFrame:
    ind = compute_indicators(o, h, l, c, p)
    n = c.size
    r = ind["r"]
    sig = ind["sigma"]
    lc = np.log(c)
    F = {}
    F["d20"], F["d50"], F["d200"] = ind["d20"], ind["d50"], ind["d200"]
    F["slope20"] = ind["slope20"]
    e20, e50, e200 = ind["ema20"], ind["ema50"], ind["ema200"]
    bull = (c > e20) & (e20 > e50) & (e50 > e200)
    bear = (c < e20) & (e20 < e50) & (e50 < e200)
    F["ema_align"] = np.where(bull, 2, np.where(bear, 0, 1)).astype(float)
    R = ind["rsi"]
    F["rsi"] = R
    F["rsi_state"] = np.where(R < ev["rsi_low"], 0, np.where(R > ev["rsi_high"], 2, 1)).astype(float)
    F["hist_n"], F["macd_n"] = ind["hist_n"], ind["macd_n"]
    F["hist_sign"] = (ind["hist_n"] > 0).astype(float)
    F["pctb"] = ind["pctb"]
    F["log_bw"] = np.log(np.where(ind["bw_n"] > 0, ind["bw_n"], np.nan))
    F["bb_state"] = np.where(c > ind["bb_up"], 2, np.where(c < ind["bb_lo"], 0, 1)).astype(float)
    A = ind["adx"]
    F["adx"], F["di_diff"] = A, ind["di_diff"]
    F["adx_regime"] = np.where(A < ev["adx_notrend"], 0, np.where(A <= ev["adx_trend"], 1,
                               np.where(ind["di_diff"] > 0, 3, 2))).astype(float)
    # benchmark: past returns / cumulative returns / volatility, normalised by sigma_t
    F["ret1"] = r / sig
    for k in (5, 20, 50):
        F[f"cum{k}"] = (lc - np.r_[np.full(k, np.nan), lc[:-k]]) / (sig * np.sqrt(k))
    r2 = r * r
    for k in (5, 20, 100):
        F[f"log_rv{k}"] = 0.5 * np.log(_roll_sum(r2, k) / k + 1e-20)
    F["log_vol_ratio"] = F["log_rv20"] - F["log_rv100"]
    F["log_sigma"] = np.log(sig)
    # "rich" proxy of the indicators' input data: 50 lagged standardised returns + 20 lagged log ranges
    lr = np.log(np.maximum(h / l, 1.0 + 1e-12))
    for k in range(n_rich_lags):
        F[f"rlag{k}"] = np.r_[np.full(k, np.nan), r[: n - k]] / sig
    for k in range(20):
        F[f"rnglag{k}"] = np.log(np.r_[np.full(k, np.nan), lr[: n - k]] / sig + 1e-6)
    # targets
    for hh in horizons:
        fwd = np.full(n, np.nan)
        fwd[:-hh] = lc[hh:] - lc[:-hh]
        rv = np.full(n, np.nan)
        cs = np.cumsum(np.r_[0.0, r2])
        rv[:-hh] = np.sqrt(cs[1 + hh:] - cs[1:-hh] if hh > 0 else 0)
        F[f"y_ret_{hh}"] = fwd / (sig * np.sqrt(hh))
        F[f"y_sign_{hh}"] = np.where(np.isnan(fwd), np.nan, (fwd > 0).astype(float))
        F[f"y_absret_{hh}"] = np.log(np.abs(fwd) + 1e-6 * sig)
        F[f"y_rv_{hh}"] = np.log(rv + 1e-12)
        F[f"raw_ret_{hh}"] = fwd
    df = pd.DataFrame(F)
    df["sigma"] = sig
    df["close"] = c
    df["open_next"] = np.r_[o[1:], np.nan]
    if times is not None:
        df["time"] = times
    df = df.iloc[p["warmup"]:].reset_index(drop=True)
    return df


def series_frame(cfg: Config, sym: str, tf: str, part: str) -> pd.DataFrame:
    seg = get_part(cfg, sym, tf, part)
    o, h, l, c = ohlc_arrays(seg)
    return build_frame(o, h, l, c, indicator_params(cfg), cfg["events"], cfg["predictive"]["horizons"],
                       times=seg["time"].to_numpy())


def quantile_edges(x: np.ndarray, k: int) -> np.ndarray:
    x = x[np.isfinite(x)]
    e = np.unique(np.quantile(x, np.linspace(0, 1, k + 1)[1:-1]))
    return e


def discretize(x: np.ndarray, edges: np.ndarray) -> np.ndarray:
    out = np.searchsorted(edges, x, side="right").astype(np.int64)
    out[~np.isfinite(x)] = -1
    return out


def frame_for(cfg: Config, sym: str, tf: str, part: str) -> pd.DataFrame:
    """Feature frame of a segment. Features of later segments are computed on the continuous
    series (so the warm-up uses preceding history); targets never cross the segment's end."""
    if part == "dev":
        return series_frame(cfg, sym, tf, "dev")
    base = "all" if part == "holdout" else "pre_holdout"
    full = series_frame(cfg, sym, tf, base)
    seg = get_part(cfg, sym, tf, part)
    t0, t1 = seg["time"].iloc[0], seg["time"].iloc[-1]
    tt = pd.to_datetime(full["time"], utc=True)
    out = full[(tt >= t0) & (tt <= t1)].reset_index(drop=True)
    # forward targets must not use data after the segment end
    hmax = max(cfg["predictive"]["horizons"])
    for h in cfg["predictive"]["horizons"]:
        cols = [c for c in out.columns if c.endswith(f"_{h}") and (c.startswith("y_") or c.startswith("raw_"))]
        out.loc[out.index[-h:], cols] = np.nan
    return out
