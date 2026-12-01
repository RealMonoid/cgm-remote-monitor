"""Experiment E - economic value of pre-defined textbook trading rules (spot, long/flat only).

Timing: the signal is computed at the close of bar t; the position is entered/exited at the OPEN
of bar t+1 (execution delay of one bar). P&L uses open-to-open log returns. One-way costs per
position change = fee + half-spread + slippage (bps, three scenarios; SOL spread/slippage x2).
Short selling is NOT modelled (spot); no leverage, no funding.

Rules (fixed in advance, no optimisation):
  EMA_TREND    long while close > EMA200
  EMA_CROSS    long while EMA20 > EMA50
  RSI_MR       enter when RSI crosses up through 30, exit when RSI crosses above 70
  MACD         long while MACD > signal (histogram > 0)
  BB_MR        enter when close < lower band, exit when close > middle band
  BB_BREAKOUT  enter when close > upper band, exit when close < middle band
  ADX_TREND    long while ADX > 25 and +DI > -DI
Benchmarks: buy & hold; timing alpha = cov(position, next return) per bar, i.e. the return of the
rule minus that of a passive position with the same average exposure.
"""
from __future__ import annotations

import numpy as np
from numba import njit

from ..config import TF_PER_YEAR
from ..indicators.core import compute_indicators

RULES = ["EMA_TREND", "EMA_CROSS", "RSI_MR", "MACD", "BB_MR", "BB_BREAKOUT", "ADX_TREND"]
E_METRICS = ["timing_alpha_ann", "sharpe_gross", "sharpe_net_low", "sharpe_net_base", "sharpe_net_high",
             "ann_ret_net_base", "max_dd_net_base", "exposure", "turnover_per_year", "n_trades",
             "net_timing_alpha_base_ann"]


@njit(cache=True)
def _state_machine(enter, exit_):
    pos = np.zeros(enter.size)
    p = 0.0
    for i in range(enter.size):
        if p == 0.0 and enter[i]:
            p = 1.0
        elif p == 1.0 and exit_[i]:
            p = 0.0
        pos[i] = p
    return pos


def _up(x, thr):
    e = np.zeros(x.size, bool)
    e[1:] = (x[1:] > thr) & (x[:-1] <= thr)
    return e


def rule_signals(ind: dict, c: np.ndarray, filters: dict | None = None) -> dict[str, np.ndarray]:
    """Desired position (0/1) at the close of each bar. NaN indicator values -> flat.
    filters: optional {rule: boolean mask} restricting ENTRIES / holding (Experiment F)."""
    with np.errstate(invalid="ignore"):
        s = {
            "EMA_TREND": (c > ind["ema200"]).astype(float),
            "EMA_CROSS": (ind["ema20"] > ind["ema50"]).astype(float),
            "MACD": (ind["hist_n"] > 0).astype(float),
            "ADX_TREND": ((ind["adx"] > 25) & (ind["pdi"] > ind["mdi"])).astype(float),
        }
        rsi = np.nan_to_num(ind["rsi"], nan=50.0)
        s["RSI_MR"] = _state_machine(_up(rsi, 30.0), rsi > 70.0)
        lo, mid, up = ind["bb_lo"], ind["bb_mid"], ind["bb_up"]
        s["BB_MR"] = _state_machine(np.nan_to_num(c < lo), np.nan_to_num(c > mid))
        s["BB_BREAKOUT"] = _state_machine(np.nan_to_num(c > up), np.nan_to_num(c < mid))
    if filters:
        for k, m in filters.items():
            if k in ("RSI_MR", "BB_MR", "BB_BREAKOUT"):
                # filter applies to entries only
                base = s[k]
                enter = np.zeros(base.size, bool)
                enter[1:] = (base[1:] > 0) & (base[:-1] == 0)
                ex = np.zeros(base.size, bool)
                ex[1:] = (base[1:] == 0) & (base[:-1] > 0)
                s[k + "+F"] = _state_machine(enter & m, ex)
            else:
                s[k + "+F"] = s[k] * m
    return s


def evaluate_rules(o, h, l, c, p: dict, tf: str, costs: dict, warmup: int, cost_mult: float = 1.0,
                   filters: dict | None = None, return_paths: bool = False):
    """Metrics per rule. Position for bar k (open_k -> open_{k+1}) = signal at close of bar k-1."""
    ind = compute_indicators(o, h, l, c, p)
    sig = rule_signals(ind, c, filters)
    ro = np.full(c.size, np.nan)
    ro[:-1] = np.log(o[1:] / o[:-1])            # open_k -> open_{k+1}, indexed by k
    k0 = warmup + 1
    ret = ro[k0:-1]
    per_year = TF_PER_YEAR[tf]
    out, paths = {}, {}
    for name, s in sig.items():
        pos = np.r_[0.0, s[:-1]][k0:-1]          # executed at the open after the signal
        dpos = np.abs(np.diff(np.r_[0.0, pos]))
        gross = pos * ret
        res = {}
        res["exposure"] = float(pos.mean())
        res["timing_alpha_ann"] = float((gross.mean() - pos.mean() * ret.mean()) * per_year)
        if return_paths:  # HAC (Newey-West, lag 20) 95% CI of the timing alpha (influence function of the covariance)
            from .exp_d import nw_mean_t
            u = (pos - pos.mean()) * (ret - ret.mean())
            t = nw_mean_t(u, 20)
            se = abs(u.mean() / t) if t != 0 and np.isfinite(t) else np.nan
            res["timing_alpha_ci_lo"] = float((u.mean() - 1.96 * se) * per_year)
            res["timing_alpha_ci_hi"] = float((u.mean() + 1.96 * se) * per_year)
        sd = gross.std()
        res["sharpe_gross"] = float(gross.mean() / sd * np.sqrt(per_year)) if sd > 0 else 0.0
        for scen, cst in costs.items():
            one_way = (cst["fee"] + cost_mult * (cst["half_spread"] + cst["slippage"])) * 1e-4
            net = gross - dpos * one_way
            sdn = net.std()
            res[f"sharpe_net_{scen}"] = float(net.mean() / sdn * np.sqrt(per_year)) if sdn > 0 else 0.0
            if scen == "base":
                res["ann_ret_net_base"] = float(net.mean() * per_year)
                eq = np.cumsum(net)
                res["max_dd_net_base"] = float(np.max(np.maximum.accumulate(np.r_[0.0, eq])[1:] - eq)) if eq.size else 0.0
                res["net_timing_alpha_base_ann"] = res["timing_alpha_ann"] - float(dpos.mean() * one_way * per_year)
                if return_paths:
                    paths[name] = net
        res["turnover_per_year"] = float(dpos.sum() / (ret.size / per_year))
        res["n_trades"] = float(dpos.sum())
        out[name] = res
    bh = {"exposure": 1.0, "timing_alpha_ann": 0.0, "ann_ret_net_base": float(ret.mean() * per_year)}
    sdb = ret.std()
    bh["sharpe_gross"] = float(ret.mean() / sdb * np.sqrt(per_year)) if sdb > 0 else 0.0
    eq = np.cumsum(ret)
    bh["max_dd_net_base"] = float(np.max(np.maximum.accumulate(np.r_[0.0, eq])[1:] - eq)) if eq.size else 0.0
    out["BUY_HOLD"] = bh
    if return_paths:
        paths["BUY_HOLD"] = ret
        return out, paths
    return out


def metrics_vector(res: dict) -> np.ndarray:
    return np.array([res[r].get(m, np.nan) for r in RULES for m in E_METRICS], dtype=float)
