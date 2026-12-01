"""Hierarchy of stochastic null models (M0-M5) with consistent synthetic OHLC bars.

Bar representation (given the previous close C_{t-1}):
    r_t = log(C_t / C_{t-1})            close-to-close log return
    g_t = log(O_t / C_{t-1})            opening gap
    u_t = log(H_t / max(O_t, C_t)) >= 0 upper wick
    d_t = log(min(O_t, C_t) / L_t) >= 0 lower wick
A path is rebuilt from (r, g, u, d) and a starting close, so every synthetic bar satisfies
L <= min(O, C) <= max(O, C) <= H by construction.

OHLC synthesis
* M1, M2, M5 move REAL bar vectors (r, g, u, d) as a unit -> the joint distribution of return,
  range and price position inside the bar is preserved exactly.
* M0, M3, M4 generate returns only. Bar shapes are drawn from real training bars with a similar
  standardised return z = r / sigma (sigma = causal EWMA volatility of the PREVIOUS returns) and
  re-scaled with the synthetic path's own sigma. This preserves the joint distribution of
  (z, g/sigma, u/sigma, d/sigma) and the scaling of intrabar ranges with local volatility.

All calibration uses the training (development) segment only.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numba import njit
from scipy import fft as sfft

MODEL_DESCRIPTIONS = {
    "M0": "Gaussian random walk: iid N(mu, s^2) log returns (drift and volatility from training data)",
    "M1": "Empirical shuffle: random permutation of training bars (returns with their intrabar shape)",
    "M2_L10": "Circular block bootstrap of training bars, block length 10",
    "M2_L100": "Circular block bootstrap of training bars, block length 100",
    "M2_L500": "Circular block bootstrap of training bars, block length 500",
    "M3": "GARCH(1,1) with standardised Student-t innovations, constant mean",
    "M4": "GJR-GARCH(1,1) with standardised Student-t innovations (leverage/asymmetry), constant mean",
    "M5": "IAAFT surrogate of training returns (exact return distribution + approx. power spectrum)",
}


# ----------------------------------------------------------------------------- bar algebra
def bars_from_ohlc(o, h, l, c):
    """Decompose OHLC into (r, g, u, d) for bars 1..n-1 plus the starting close c[0]."""
    lc = np.log(c)
    r = np.diff(lc)
    g = np.log(o[1:]) - lc[:-1]
    u = np.log(h[1:]) - np.log(np.maximum(o[1:], c[1:]))
    d = np.log(np.minimum(o[1:], c[1:])) - np.log(l[1:])
    return r, g, np.maximum(u, 0.0), np.maximum(d, 0.0)


@njit(cache=True)
def ohlc_from_bars(c0, r, g, u, d):
    n = r.size + 1
    o = np.empty(n)
    h = np.empty(n)
    l = np.empty(n)
    c = np.empty(n)
    o[0] = c0
    h[0] = c0
    l[0] = c0
    c[0] = c0
    lc = np.log(c0)
    for t in range(1, n):
        lo_ = lc + g[t - 1]
        lc = lc + r[t - 1]
        mx = max(lo_, lc)
        mn = min(lo_, lc)
        o[t] = np.exp(lo_)
        c[t] = np.exp(lc)
        h[t] = np.exp(mx + u[t - 1])
        l[t] = np.exp(mn - d[t - 1])
    return o, h, l, c


@njit(cache=True)
def ewma_vol_prev(r, span, v0):
    """sigma_t from returns strictly before t (predictive). v0 = initial variance."""
    lam = 1.0 - 2.0 / (span + 1.0)
    out = np.empty(r.size)
    v = v0
    for i in range(r.size):
        out[i] = np.sqrt(v)
        v = lam * v + (1.0 - lam) * r[i] * r[i]
    return out


# ----------------------------------------------------------------------------- GARCH
@njit(cache=True)
def garch_sim(n, mu, omega, alpha, gamma, beta, nu, h0, z_raw):
    """GJR-GARCH(1,1)-t simulation (gamma=0 -> GARCH). Returns (r, sigma). z_raw ~ t(nu)."""
    r = np.empty(n)
    sig = np.empty(n)
    scale = np.sqrt((nu - 2.0) / nu)
    h = h0
    for t in range(n):
        s = np.sqrt(h)
        e = s * z_raw[t] * scale
        r[t] = mu + e
        sig[t] = s
        h = omega + (alpha + (gamma if e < 0 else 0.0)) * e * e + beta * h
    return r, sig


@njit(cache=True)
def garch_filter(r, mu, omega, alpha, gamma, beta, h0):
    """Conditional variance path h_t given parameters (h_t uses returns before t)."""
    h = np.empty(r.size + 1)
    h[0] = h0
    for t in range(r.size):
        e = r[t] - mu
        h[t + 1] = omega + (alpha + (gamma if e < 0 else 0.0)) * e * e + beta * h[t]
    return h


def fit_garch(r: np.ndarray, asym: bool) -> dict:
    """Fit (GJR-)GARCH(1,1)-t with the `arch` package on 100*r. Returns parameters in return units."""
    from arch import arch_model
    scale = 100.0 / np.std(r)  # numerically convenient scaling, undone below
    x = r * scale
    am = arch_model(x, mean="Constant", vol="GARCH", p=1, o=1 if asym else 0, q=1, dist="t", rescale=False)
    res = am.fit(disp="off", options={"maxiter": 500})
    pr = res.params
    s2 = scale ** 2
    par = {
        "mu": float(pr["mu"] / scale),
        "omega": float(pr["omega"] / s2),
        "alpha": float(pr["alpha[1]"]),
        "gamma": float(pr["gamma[1]"]) if asym else 0.0,
        "beta": float(pr["beta[1]"]),
        "nu": float(pr["nu"]),
        "loglik": float(res.loglikelihood),
        "converged": int(res.convergence_flag) == 0,
    }
    par["persistence"] = par["alpha"] + 0.5 * par["gamma"] + par["beta"]
    h = res.conditional_volatility / scale
    par["h0"] = float(h[0] ** 2)
    par["h_end_next"] = float(garch_filter(r, par["mu"], par["omega"], par["alpha"], par["gamma"],
                                           par["beta"], par["h0"])[-1])
    return par


# ----------------------------------------------------------------------------- IAAFT
def iaaft(x: np.ndarray, rng: np.random.Generator, max_iter: int = 50, tol: float = 1e-5):
    """Iterative amplitude adjusted Fourier transform surrogate (Schreiber & Schmitz 1996).
    Returns (permutation index into x, n_iter). The output x[perm] has exactly the values of x."""
    n = x.size
    sorted_idx = np.argsort(x, kind="stable")
    x32 = x.astype(np.float32)          # float32 FFTs: ~2x faster, rank ordering unaffected in practice
    sorted_vals = x32[sorted_idx]
    amp = np.abs(sfft.rfft(x32))
    perm = rng.permutation(n)
    y = x32[perm]
    prev_ranks = None
    it = 0
    for it in range(1, max_iter + 1):
        Y = sfft.rfft(y)
        mag = np.abs(Y)
        mag[mag == 0] = 1.0
        y = sfft.irfft(amp * (Y / mag), n).astype(np.float32, copy=False)
        ranks = np.argsort(y, kind="stable")
        if prev_ranks is not None:
            changed = np.count_nonzero(ranks != prev_ranks) / n
            if changed < tol:
                prev_ranks = ranks
                break
        prev_ranks = ranks
        y = np.empty(n, np.float32)
        y[ranks] = sorted_vals
    out_perm = np.empty(n, np.int64)
    out_perm[prev_ranks] = sorted_idx
    return out_perm, it


# ----------------------------------------------------------------------------- calibration
@dataclass
class Calibration:
    """Everything a null model needs, estimated on the training segment only."""
    r: np.ndarray
    g: np.ndarray
    u: np.ndarray
    d: np.ndarray
    c0: float
    shape_span: int
    zbins: int
    garch: dict = field(default_factory=dict)
    gjr: dict = field(default_factory=dict)
    z_edges: np.ndarray | None = None
    z_bin_members: list | None = None
    zs: np.ndarray | None = None

    @classmethod
    def from_ohlc(cls, o, h, l, c, shape_span: int = 20, zbins: int = 40, fit: bool = True):
        r, g, u, d = bars_from_ohlc(o, h, l, c)
        cal = cls(r=r, g=g, u=u, d=d, c0=float(c[0]), shape_span=shape_span, zbins=zbins)
        cal._prepare_shapes()
        if fit:
            cal.garch = fit_garch(r, asym=False)
            cal.gjr = fit_garch(r, asym=True)
        return cal

    def _prepare_shapes(self):
        v0 = float(np.mean(self.r[: min(self.r.size, 500)] ** 2))
        sig = ewma_vol_prev(self.r, self.shape_span, v0)
        sig = np.where(sig > 0, sig, np.median(sig[sig > 0]))
        z = self.r / sig
        self.zs = np.column_stack([self.g / sig, self.u / sig, self.d / sig])
        qs = np.quantile(z, np.linspace(0, 1, self.zbins + 1))
        qs[0], qs[-1] = -np.inf, np.inf
        self.z_edges = np.unique(qs)
        b = np.clip(np.searchsorted(self.z_edges, z, side="right") - 1, 0, self.z_edges.size - 2)
        self.z_bin_members = [np.where(b == k)[0] for k in range(self.z_edges.size - 1)]

    # -------------------------------------------------------------- shapes for return-only models
    def shapes_for(self, r_syn: np.ndarray, rng: np.random.Generator):
        v0 = float(np.mean(self.r[: min(self.r.size, 500)] ** 2))
        sig = ewma_vol_prev(r_syn, self.shape_span, v0)
        sig = np.where(sig > 0, sig, np.sqrt(v0))
        z = r_syn / sig
        b = np.clip(np.searchsorted(self.z_edges, z, side="right") - 1, 0, self.z_edges.size - 2)
        pick = np.empty(r_syn.size, np.int64)
        for k, members in enumerate(self.z_bin_members):
            idx = np.where(b == k)[0]
            if idx.size:
                pick[idx] = members[rng.integers(0, members.size, idx.size)]
        sh = self.zs[pick] * sig[:, None]
        return sh[:, 0], np.maximum(sh[:, 1], 0.0), np.maximum(sh[:, 2], 0.0)


def _block_index(n_src: int, n_out: int, L: int, rng) -> np.ndarray:
    nb = int(np.ceil(n_out / L))
    starts = rng.integers(0, n_src, nb)
    idx = (starts[:, None] + np.arange(L)[None, :]) % n_src
    return idx.ravel()[:n_out]


def generate(model: str, cal: Calibration, n_bars: int, rng: np.random.Generator,
             c0: float | None = None, h0: float | None = None, iaaft_max_iter: int = 50):
    """Generate one synthetic OHLC path with n_bars bars (including the starting bar).
    Returns (o, h, l, c, info)."""
    m = n_bars - 1
    c0 = cal.c0 if c0 is None else c0
    info: dict = {}
    if model == "M0":
        r = rng.normal(cal.r.mean(), cal.r.std(), m)
        g, u, d = cal.shapes_for(r, rng)
    elif model == "M1":
        idx = rng.integers(0, cal.r.size, m) if m > cal.r.size else rng.permutation(cal.r.size)[:m]
        r, g, u, d = cal.r[idx], cal.g[idx], cal.u[idx], cal.d[idx]
    elif model.startswith("M2_L"):
        L = int(model[4:])
        idx = _block_index(cal.r.size, m, L, rng)
        r, g, u, d = cal.r[idx], cal.g[idx], cal.u[idx], cal.d[idx]
    elif model in ("M3", "M4"):
        p = cal.garch if model == "M3" else cal.gjr
        hh = p["h0"] if h0 is None else h0
        zr = rng.standard_t(p["nu"], m)
        r, sig = garch_sim(m, p["mu"], p["omega"], p["alpha"], p["gamma"], p["beta"], p["nu"], hh, zr)
        g, u, d = cal.shapes_for(r, rng)
    elif model == "M5":
        perm, it = iaaft(cal.r, rng, max_iter=iaaft_max_iter)
        info["iaaft_iter"] = it
        if m <= cal.r.size:  # random contiguous window of the (circular) surrogate
            s = int(rng.integers(0, cal.r.size))
            perm = np.roll(perm, -s)[:m]
        else:
            perm = np.resize(perm, m)
        r, g, u, d = cal.r[perm], cal.g[perm], cal.u[perm], cal.d[perm]
    else:
        raise ValueError(model)
    o, h, l, c = ohlc_from_bars(c0, np.ascontiguousarray(r), np.ascontiguousarray(g),
                                np.ascontiguousarray(u), np.ascontiguousarray(d))
    return o, h, l, c, info


def block_bootstrap_real(o, h, l, c, rng, block: int):
    """Moving-block bootstrap of the REAL segment (bar vectors) for confidence intervals."""
    r, g, u, d = bars_from_ohlc(o, h, l, c)
    nb = int(np.ceil(r.size / block))
    starts = rng.integers(0, r.size - block + 1, nb)
    idx = (starts[:, None] + np.arange(block)[None, :]).ravel()[: r.size]
    return ohlc_from_bars(float(c[0]), r[idx], g[idx], u[idx], d[idx])
