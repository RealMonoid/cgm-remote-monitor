"""Discrete mutual information with surrogate-based bias correction.

MI(X;Y)    : plug-in estimate in bits on discretised variables.
Bias / H0  : circular-shift surrogates (Y fixed, X shifted by a random offset >= min_shift) keep the
             autocorrelation of both series but break their alignment -> MI_corrected = MI - E[MI_shift],
             p = (1 + #{MI_shift >= MI}) / (N + 1).
CMI(X;Y|B) : plug-in conditional MI. Null / bias by circular shifts of X against the aligned (Y, B).
             NOTE: the local-permutation null (X permuted within B-strata, Runge 2018) was rejected
             because it was strongly anti-conservative on the iid negative control (overlapping,
             autocorrelated targets violate exchangeability).
"""
from __future__ import annotations

import numpy as np
from numba import njit


@njit(cache=True)
def _mi_counts(x, y, kx, ky, shift):
    n = x.size
    C = np.zeros((kx, ky))
    tot = 0.0
    for i in range(n):
        j = i + shift
        if j >= n:
            j -= n
        a = x[j]
        b = y[i]
        if a >= 0 and b >= 0:
            C[a, b] += 1.0
            tot += 1.0
    if tot == 0:
        return 0.0
    px = C.sum(axis=1) / tot
    py = C.sum(axis=0) / tot
    mi = 0.0
    for a in range(kx):
        for b in range(ky):
            if C[a, b] > 0:
                p = C[a, b] / tot
                mi += p * np.log2(p / (px[a] * py[b]))
    return mi


@njit(cache=True)
def _cmi(x, y, z, kx, ky, kz, shift=0):
    """Plug-in CMI(X;Y|Z) in bits; X is read with a circular shift (0 = aligned)."""
    n = x.size
    C = np.zeros((kz, kx, ky))
    tot = 0.0
    for i in range(n):
        j = i + shift
        if j >= n:
            j -= n
        if x[j] >= 0 and y[i] >= 0 and z[i] >= 0:
            C[z[i], x[j], y[i]] += 1.0
            tot += 1.0
    if tot == 0:
        return 0.0
    cmi = 0.0
    for c in range(kz):
        nz = C[c].sum()
        if nz == 0:
            continue
        pxz = C[c].sum(axis=1)
        pyz = C[c].sum(axis=0)
        for a in range(kx):
            for b in range(ky):
                if C[c, a, b] > 0:
                    cmi += (C[c, a, b] / tot) * np.log2(C[c, a, b] * nz / (pxz[a] * pyz[b]))
    return cmi


def mi_test(x: np.ndarray, y: np.ndarray, n_shift: int, rng: np.random.Generator, min_shift: int) -> dict:
    kx, ky = int(x.max()) + 1, int(y.max()) + 1
    mi = _mi_counts(x, y, kx, ky, 0)
    n = x.size
    lo, hi = min_shift, n - min_shift
    if hi <= lo:
        return {"mi": mi, "mi_null_mean": np.nan, "mi_corr": np.nan, "p": np.nan}
    shifts = rng.integers(lo, hi, n_shift)
    null = np.array([_mi_counts(x, y, kx, ky, int(s)) for s in shifts])
    return {"mi": mi, "mi_null_mean": float(null.mean()), "mi_null_q95": float(np.quantile(null, 0.95)),
            "mi_corr": float(mi - null.mean()), "p": float((1 + np.sum(null >= mi)) / (n_shift + 1))}


def cmi_test(x: np.ndarray, y: np.ndarray, z: np.ndarray, n_perm: int, rng: np.random.Generator) -> dict:
    ok = (x >= 0) & (y >= 0) & (z >= 0)
    x, y, z = x[ok], y[ok], z[ok]
    kx, ky, kz = int(x.max()) + 1, int(y.max()) + 1, int(z.max()) + 1
    cmi = _cmi(x, y, z, kx, ky, kz)
    order = np.argsort(z, kind="stable")
    bounds = np.searchsorted(z[order], np.arange(kz + 1))
    null = np.empty(n_perm)
    xp = x.copy()
    for b in range(n_perm):
        for s in range(kz):
            idx = order[bounds[s]:bounds[s + 1]]
            xp[idx] = x[idx[rng.permutation(idx.size)]]
        null[b] = _cmi(xp, y, z, kx, ky, kz)
    return {"cmi": cmi, "cmi_null_mean": float(null.mean()), "cmi_corr": float(cmi - null.mean()),
            "p": float((1 + np.sum(null >= cmi)) / (n_perm + 1))}


def entropy_bits(y: np.ndarray) -> float:
    y = y[y >= 0]
    p = np.bincount(y) / y.size
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def cmi_shift_test(x, y, z, n_shift: int, rng: np.random.Generator, min_shift: int) -> dict:
    kx, ky, kz = int(x.max()) + 1, int(y.max()) + 1, int(z.max()) + 1
    cmi = _cmi(x, y, z, kx, ky, kz, 0)
    n = x.size
    if n - 2 * min_shift <= 0:
        return {"cmi": cmi, "cmi_null_mean": np.nan, "cmi_corr": np.nan, "p": np.nan}
    shifts = rng.integers(min_shift, n - min_shift, n_shift)
    null = np.array([_cmi(x, y, z, kx, ky, kz, int(s)) for s in shifts])
    return {"cmi": cmi, "cmi_null_mean": float(null.mean()), "cmi_corr": float(cmi - null.mean()),
            "p": float((1 + np.sum(null >= cmi)) / (n_shift + 1))}
