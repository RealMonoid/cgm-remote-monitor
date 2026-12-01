"""Monte-Carlo inference: empirical p-values, effect sizes, distribution distances, FDR control."""
from __future__ import annotations

import numpy as np


def mc_pvalue_two_sided(obs: float, null: np.ndarray) -> float:
    """Two-sided empirical p-value (doubling the smaller tail), with the +1 correction
    p = min(1, 2 * min(1 + #{null >= obs}, 1 + #{null <= obs}) / (N + 1)) (Davison & Hinkley)."""
    null = null[np.isfinite(null)]
    if not np.isfinite(obs) or null.size == 0:
        return np.nan
    n = null.size
    hi = (1 + np.sum(null >= obs)) / (n + 1)
    lo = (1 + np.sum(null <= obs)) / (n + 1)
    return float(min(1.0, 2 * min(hi, lo)))


def _gpd_tail_p(excess_obs: float, tail: np.ndarray, frac: float) -> float | None:
    """P(X > u + excess_obs) = frac * GPD.sf(excess_obs) fitted to the exceedances `tail` (>0)."""
    from scipy.stats import genpareto
    if tail.size < 20 or np.ptp(tail) == 0:
        return None
    try:
        c, loc, scale = genpareto.fit(tail, floc=0.0)
    except Exception:
        return None
    if not np.isfinite(scale) or scale <= 0:
        return None
    return float(max(frac * genpareto.sf(excess_obs, c, 0.0, scale), 1e-12))


def mc_pvalue_two_sided_gpd(obs: float, null: np.ndarray, min_exceed: int = 10, tail_frac: float = 0.1) -> float:
    """Two-sided MC p-value; in the far tail (< min_exceed null values beyond obs) the tail probability
    is estimated with a generalised Pareto fit to the most extreme 10 % of the null distribution
    (Knijnenburg et al. 2009, Bioinformatics 25:i161). Falls back to the empirical p-value."""
    null = null[np.isfinite(null)]
    if not np.isfinite(obs) or null.size == 0:
        return np.nan
    p_emp = mc_pvalue_two_sided(obs, null)
    n = null.size
    n_hi = np.sum(null >= obs)
    n_lo = np.sum(null <= obs)
    if min(n_hi, n_lo) >= min_exceed:
        return p_emp
    if n_hi < n_lo:  # upper tail
        u = np.quantile(null, 1 - tail_frac)
        p1 = _gpd_tail_p(obs - u, null[null > u] - u, tail_frac) if obs > u else None
    else:
        u = np.quantile(null, tail_frac)
        p1 = _gpd_tail_p(u - obs, u - null[null < u], tail_frac) if obs < u else None
    if p1 is None:
        return p_emp
    return float(min(1.0, 2 * p1))


def mc_pvalue_upper(obs: float, null: np.ndarray) -> float:
    null = null[np.isfinite(null)]
    if not np.isfinite(obs) or null.size == 0:
        return np.nan
    return float((1 + np.sum(null >= obs)) / (null.size + 1))


def effect_size(obs: float, null: np.ndarray) -> dict:
    null = null[np.isfinite(null)]
    if null.size < 3 or not np.isfinite(obs):
        return {"null_mean": np.nan, "null_sd": np.nan, "z": np.nan, "percentile": np.nan,
                "null_q025": np.nan, "null_q975": np.nan}
    m, s = float(null.mean()), float(null.std(ddof=1))
    return {"null_mean": m, "null_sd": s, "z": (obs - m) / s if s > 0 else (0.0 if obs == m else np.sign(obs - m) * np.inf),
            "percentile": float(100.0 * (np.sum(null < obs) + 0.5 * np.sum(null == obs)) / null.size),
            "null_q025": float(np.quantile(null, 0.025)), "null_q975": float(np.quantile(null, 0.975))}


def bh(p: np.ndarray) -> np.ndarray:
    """Benjamini-Hochberg q-values (step-up), NaNs passed through."""
    p = np.asarray(p, float)
    q = np.full_like(p, np.nan)
    ok = np.isfinite(p)
    pv = p[ok]
    m = pv.size
    if m == 0:
        return q
    order = np.argsort(pv)
    ranked = pv[order] * m / np.arange(1, m + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(ranked, 1.0)
    q[ok] = out
    return q


def by(p: np.ndarray) -> np.ndarray:
    """Benjamini-Yekutieli q-values (valid under arbitrary dependence)."""
    p = np.asarray(p, float)
    m = np.isfinite(p).sum()
    c = np.sum(1.0 / np.arange(1, m + 1)) if m else 1.0
    return np.minimum(bh(p) * c, 1.0)


# ----------------------------------------------------------------------------- distances
def _cdf(counts: np.ndarray) -> np.ndarray:
    c = np.asarray(counts, float)
    s = c.sum(axis=-1, keepdims=True)
    return np.cumsum(c, axis=-1) / np.where(s > 0, s, 1)


def wasserstein_hist(a: np.ndarray, b: np.ndarray, width: float) -> np.ndarray:
    """W1 between histograms on identical equal-width bins (broadcasts over leading axes)."""
    return np.abs(_cdf(a) - _cdf(b)).sum(axis=-1) * width


def ks_hist(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.abs(_cdf(a) - _cdf(b)).max(axis=-1)


def jsd_hist(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Jensen-Shannon divergence in bits."""
    pa = np.asarray(a, float)
    pb = np.asarray(b, float)
    pa = pa / pa.sum(axis=-1, keepdims=True)
    pb = pb / pb.sum(axis=-1, keepdims=True)
    m = 0.5 * (pa + pb)

    def kl(p, q):
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(p > 0, p * np.log2(p / np.where(q > 0, q, 1)), 0.0)
        return t.sum(axis=-1)
    return 0.5 * kl(pa, m) + 0.5 * kl(pb, m)


def distance_tests(real_hist: np.ndarray, null_hists: np.ndarray, width: float) -> dict:
    """Monte-Carlo test of a value distribution: distance of the real histogram to the null
    mixture vs. distances of each surrogate to the leave-one-out mixture of the others."""
    N = null_hists.shape[0]
    # normalise each surrogate to a probability vector so that the mixture is an equal-weight barycentre
    P = null_hists / null_hists.sum(axis=1, keepdims=True)
    mix = P.mean(axis=0)
    loo = (mix[None, :] * N - P) / (N - 1)
    pr = real_hist / real_hist.sum()
    out = {}
    for name, fn in (("W1", lambda a, b: wasserstein_hist(a, b, width)), ("KS", ks_hist), ("JSD", jsd_hist)):
        obs = float(fn(pr, mix))
        null = fn(P, loo)
        out[name] = {"obs": obs, "p": mc_pvalue_upper(obs, null), "null_median": float(np.median(null)),
                     "ratio": obs / float(np.median(null)) if np.median(null) > 0 else np.nan,
                     "z": (obs - null.mean()) / null.std(ddof=1) if null.std(ddof=1) > 0 else np.nan}
    return out


def bootstrap_ci(values: np.ndarray, level: float = 0.95) -> tuple[float, float]:
    v = values[np.isfinite(values)]
    if v.size < 10:
        return np.nan, np.nan
    a = (1 - level) / 2
    return float(np.quantile(v, a)), float(np.quantile(v, 1 - a))
