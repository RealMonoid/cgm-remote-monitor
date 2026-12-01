"""Negative and positive control series with KNOWN data-generating processes.

OHLC bars are produced by simulating each bar as 16 Gaussian sub-steps (genuine intrabar paths:
high/low are the maxima/minima of the sub-path), so the controls do not reuse real bar shapes.

NEG_IID    : iid Gaussian returns                      -> nothing should be detected
NEG_GARCH  : GARCH(1,1)-t returns, no predictability   -> volatility structure only
POS_MOM    : AR(1) phi=+0.05 with GARCH-t errors       -> genuine linear momentum
POS_MR     : AR(1) phi=-0.05 with GARCH-t errors       -> genuine linear mean reversion
POS_REGIME : Markov-switching drift (+/-0.1 sigma, stay prob 0.995) -> genuine persistent trends
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from numba import njit

from ..config import Config, rng_for

CONTROL_NAMES = ["NEG_IID", "NEG_GARCH", "POS_MOM", "POS_MR", "POS_REGIME"]
CONTROL_TRUTH = {
    "NEG_IID": "iid Gaussian returns: no dependence of any kind",
    "NEG_GARCH": "GARCH(1,1)-t: volatility clustering, no return predictability",
    "POS_MOM": "AR(1) phi=+0.05 + GARCH-t: linear momentum (return predictability at lag 1)",
    "POS_MR": "AR(1) phi=-0.05 + GARCH-t: linear mean reversion",
    "POS_REGIME": "hidden Markov drift +/-0.1 sigma per bar, expected regime length 200 bars: nonlinear persistent trends",
}


@njit(cache=True)
def _garch_ar(n, phi, omega, alpha, beta, nu_scale, z, drift):
    r = np.empty(n)
    sig = np.empty(n)
    h = omega / (1.0 - alpha - beta)
    e_prev = 0.0
    r_prev = 0.0
    for t in range(n):
        s = np.sqrt(h)
        e = s * z[t] * nu_scale
        r[t] = phi * r_prev + drift[t] * s + e
        sig[t] = s
        h = omega + alpha * e * e + beta * h
        e_prev = e
        r_prev = r[t]
    return r, sig


def _bars_from_returns(r, sig, rng, k=16, p0=100.0):
    n = r.size
    steps = rng.normal(0.0, 1.0, (n, k))
    # Brownian bridge-like sub-path whose end point equals the bar return
    path = np.cumsum(steps, axis=1)
    path = path - path[:, -1:] * (np.arange(1, k + 1) / k)[None, :]
    path = path * (sig[:, None] / np.sqrt(k)) + r[:, None] * (np.arange(1, k + 1) / k)[None, :]
    lc_prev = np.log(p0) + np.r_[0.0, np.cumsum(r)[:-1]]
    hi = lc_prev + np.maximum(path.max(axis=1), 0.0)
    lo = lc_prev + np.minimum(path.min(axis=1), 0.0)
    close = lc_prev + r
    return np.exp(lc_prev), np.exp(hi), np.exp(lo), np.exp(close)


def make_control(name: str, n: int, cfg: Config) -> pd.DataFrame:
    rng = rng_for(cfg.seed, "control", name)
    g = cfg["controls"]["garch"]
    nu = g["nu"]
    zt = rng.standard_t(nu, n)
    scale = np.sqrt((nu - 2) / nu)
    zero = np.zeros(n)
    if name == "NEG_IID":
        sig = np.full(n, 0.01)
        r = rng.normal(0.0, 0.01, n)
    elif name == "NEG_GARCH":
        r, sig = _garch_ar(n, 0.0, g["omega"] * 1e-4, g["alpha"], g["beta"], scale, zt, zero)
    elif name in ("POS_MOM", "POS_MR"):
        phi = 0.05 if name == "POS_MOM" else -0.05
        r, sig = _garch_ar(n, phi, g["omega"] * 1e-4, g["alpha"], g["beta"], scale, zt, zero)
    elif name == "POS_REGIME":
        state = np.empty(n)
        s = 1.0
        u = rng.random(n)
        for t in range(n):
            if u[t] > 0.995:
                s = -s
            state[t] = s
        sig = np.full(n, 0.01)
        r = rng.normal(0.0, 0.01, n) + 0.1 * 0.01 * state
    else:
        raise ValueError(name)
    o, h, l, c = _bars_from_returns(r, sig, rng)
    t = pd.date_range("2000-01-01", periods=n, freq="h", tz="UTC")
    return pd.DataFrame({"open_time": (t.asi8 // 10 ** 6), "open": o, "high": h, "low": l, "close": c,
                         "volume": 1.0, "n_trades": 1, "time": t})


def build_controls(cfg: Config) -> list[str]:
    out = cfg.path("checkpoints") / "controls"
    out.mkdir(parents=True, exist_ok=True)
    n = cfg["controls"]["length"]
    syms = []
    for name in CONTROL_NAMES:
        sym = f"CTRL_{name}"
        p = out / f"{sym}_1h.parquet"
        if not p.exists():
            make_control(name, n, cfg).to_parquet(p, index=False)
        syms.append(sym)
    return syms
