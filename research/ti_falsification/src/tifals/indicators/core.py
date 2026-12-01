"""Numba implementations of the five indicator families.

Seeding conventions follow TA-Lib exactly (validated in tests/test_indicators.py):
* EMA  : seeded with the SMA of the first n values (first output at index n-1).
* RSI  : Wilder smoothing, seeded with simple averages of the first n changes (first output at n).
* MACD : EMA(12) - EMA(26) of close, signal = EMA(9) of the MACD line (TA-Lib uses a slightly
         different start-up alignment; values agree after the warm-up period).
* BB   : SMA(20) +- 2 * population standard deviation (ddof=0).
* ADX  : Wilder's DM/TR smoothing with TA-Lib start-up (first output at index 2n-1).
All outputs are NaN during the start-up period. No function looks at future data.
"""
from __future__ import annotations

import numpy as np
from numba import njit

NAN = np.nan


@njit(cache=True)
def ema(x, n):
    out = np.full(x.size, NAN)
    if x.size < n:
        return out
    a = 2.0 / (n + 1.0)
    s = 0.0
    for i in range(n):
        s += x[i]
    prev = s / n
    out[n - 1] = prev
    for i in range(n, x.size):
        prev = a * x[i] + (1.0 - a) * prev
        out[i] = prev
    return out


@njit(cache=True)
def ema_from(x, n, start):
    """EMA over x[start:], seeded by SMA of x[start:start+n] (used for the MACD signal line)."""
    out = np.full(x.size, NAN)
    if x.size - start < n:
        return out
    a = 2.0 / (n + 1.0)
    s = 0.0
    for i in range(start, start + n):
        s += x[i]
    prev = s / n
    out[start + n - 1] = prev
    for i in range(start + n, x.size):
        prev = a * x[i] + (1.0 - a) * prev
        out[i] = prev
    return out


@njit(cache=True)
def rsi(c, n):
    out = np.full(c.size, NAN)
    if c.size <= n:
        return out
    up = 0.0
    dn = 0.0
    for i in range(1, n + 1):
        d = c[i] - c[i - 1]
        if d > 0:
            up += d
        else:
            dn -= d
    up /= n
    dn /= n
    out[n] = 100.0 * up / (up + dn) if up + dn > 0 else 0.0
    for i in range(n + 1, c.size):
        d = c[i] - c[i - 1]
        u = d if d > 0 else 0.0
        v = -d if d < 0 else 0.0
        up = (up * (n - 1) + u) / n
        dn = (dn * (n - 1) + v) / n
        out[i] = 100.0 * up / (up + dn) if up + dn > 0 else 0.0
    return out


@njit(cache=True)
def macd(c, fast, slow, sig):
    ef = ema(c, fast)
    es = ema(c, slow)
    line = ef - es
    signal = ema_from(line, sig, slow - 1)
    return line, signal, line - signal


@njit(cache=True)
def bollinger(c, n, k):
    mid = np.full(c.size, NAN)
    sd = np.full(c.size, NAN)
    s = 0.0
    s2 = 0.0
    for i in range(c.size):
        s += c[i]
        s2 += c[i] * c[i]
        if i >= n:
            s -= c[i - n]
            s2 -= c[i - n] * c[i - n]
        if i >= n - 1:
            # recompute exactly every 1000 bars to avoid cancellation drift
            if i % 1000 == 0:
                s = 0.0
                s2 = 0.0
                for j in range(i - n + 1, i + 1):
                    s += c[j]
                    s2 += c[j] * c[j]
            m = s / n
            var = s2 / n - m * m
            mid[i] = m
            sd[i] = np.sqrt(var) if var > 0 else 0.0
    return mid, mid + k * sd, mid - k * sd


@njit(cache=True)
def adx(h, l, c, n):
    """Returns (adx, plus_di, minus_di, atr) with TA-Lib start-up conventions."""
    N = c.size
    out = np.full(N, NAN)
    pdi = np.full(N, NAN)
    mdi = np.full(N, NAN)
    atr = np.full(N, NAN)
    if N < 2 * n:
        return out, pdi, mdi, atr
    sp = 0.0
    sm = 0.0
    st = 0.0
    for i in range(1, n):
        up = h[i] - h[i - 1]
        dn = l[i - 1] - l[i]
        if up > 0 and up > dn:
            sp += up
        if dn > 0 and dn > up:
            sm += dn
        st += max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    sdx = 0.0
    a = 0.0
    for i in range(n, N):
        up = h[i] - h[i - 1]
        dn = l[i - 1] - l[i]
        dp = up if (up > 0 and up > dn) else 0.0
        dm = dn if (dn > 0 and dn > up) else 0.0
        tr = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
        sp = sp - sp / n + dp
        sm = sm - sm / n + dm
        st = st - st / n + tr
        if st > 0:
            p = 100.0 * sp / st
            m = 100.0 * sm / st
        else:
            p = 0.0
            m = 0.0
        pdi[i] = p
        mdi[i] = m
        atr[i] = st / n
        dx = 100.0 * abs(p - m) / (p + m) if (p + m) > 0 else 0.0
        if i < 2 * n:
            sdx += dx
            if i == 2 * n - 1:
                a = sdx / n
                out[i] = a
        else:
            a = (a * (n - 1) + dx) / n
            out[i] = a
    return out, pdi, mdi, atr


@njit(cache=True)
def ewma_vol(r, span):
    """Causal EWMA volatility of returns (uses r[t] and earlier). r[0] is treated as 0."""
    lam = 1.0 - 2.0 / (span + 1.0)
    out = np.empty(r.size)
    # seed with the first non-trivial squared return to avoid a zero start
    v = 0.0
    seeded = False
    for i in range(r.size):
        x = r[i] * r[i]
        if not seeded:
            if x > 0:
                v = x
                seeded = True
        else:
            v = lam * v + (1.0 - lam) * x
        out[i] = np.sqrt(v) if v > 0 else NAN
    return out


@njit(cache=True)
def rolling_rms_lag(x, w):
    """sqrt(mean(x[t-w..t-1]^2)) using only strictly past values (NaN-aware: NaNs skipped)."""
    out = np.full(x.size, NAN)
    s = 0.0
    k = 0
    for i in range(x.size):
        if i - 1 >= 0 and not np.isnan(x[i - 1]):
            s += x[i - 1] * x[i - 1]
            k += 1
        if i - 1 - w >= 0 and not np.isnan(x[i - 1 - w]):
            s -= x[i - 1 - w] * x[i - 1 - w]
            k -= 1
        if k >= w // 2 and s > 0:
            out[i] = np.sqrt(s / k)
    return out


@njit(cache=True)
def rolling_extreme_flags(x, w):
    """new_low[t]: x[t] < min(x[t-w..t-1]); new_high[t]: x[t] > max(x[t-w..t-1]). O(n) deques."""
    n = x.size
    lo = np.zeros(n, np.bool_)
    hi = np.zeros(n, np.bool_)
    qmin = np.empty(n, np.int64)
    qmax = np.empty(n, np.int64)
    h1 = 0
    t1 = 0
    h2 = 0
    t2 = 0
    for i in range(n):
        # window of previous values is indices [i-w, i-1]
        while h1 < t1 and qmin[h1] < i - w:
            h1 += 1
        while h2 < t2 and qmax[h2] < i - w:
            h2 += 1
        if i >= w and not np.isnan(x[i]):
            if h1 < t1 and x[i] < x[qmin[h1]]:
                lo[i] = True
            if h2 < t2 and x[i] > x[qmax[h2]]:
                hi[i] = True
        if not np.isnan(x[i]):
            while h1 < t1 and x[qmin[t1 - 1]] >= x[i]:
                t1 -= 1
            qmin[t1] = i
            t1 += 1
            while h2 < t2 and x[qmax[t2 - 1]] <= x[i]:
                t2 -= 1
            qmax[t2] = i
            t2 += 1
    return lo, hi


def compute_indicators(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, p: dict) -> dict:
    """All raw and normalised indicator series for one OHLC path.

    Normalisation (scale-free, comparable across assets and timeframes):
      sigma_t  : causal EWMA volatility of close-to-close log returns (span p['vol_span'])
      d_n      : log(C/EMA_n) / sigma_t                (distance in one-bar volatility units)
      slope_n  : log(EMA_n,t / EMA_n,t-1) / sigma_t
      macd_n   : MACD / (C * sigma_t), likewise signal and histogram
      pctb     : (C - lower) / (upper - lower)
      bw_n     : (upper - lower) / (middle * sigma_t)
      RSI, ADX, +DI, -DI are already scale-free (0..100).
    """
    lc = np.log(c)
    r = np.empty_like(c)
    r[0] = 0.0
    r[1:] = np.diff(lc)
    sig = ewma_vol(r, p["vol_span"])
    out = {"r": r, "sigma": sig}
    for n in p["ema"]:
        e = ema(c, n)
        out[f"ema{n}"] = e
        le = np.log(e)
        out[f"d{n}"] = (lc - le) / sig
        sl = np.full_like(c, np.nan)
        sl[1:] = np.diff(le)
        out[f"slope{n}"] = sl / sig
    out["rsi"] = rsi(c, p["rsi"])
    f, s, g = p["macd"]
    line, signal, hist = macd(c, f, s, g)
    den = c * sig
    out["macd_n"] = line / den
    out["macd_sig_n"] = signal / den
    out["hist_n"] = hist / den
    mid, up, lo = bollinger(c, p["bb_n"], p["bb_k"])
    out["bb_mid"], out["bb_up"], out["bb_lo"] = mid, up, lo
    width = up - lo
    with np.errstate(invalid="ignore", divide="ignore"):
        out["pctb"] = np.where(width > 0, (c - lo) / width, 0.5)
        out["bw_n"] = width / (mid * sig)
    a, pdi, mdi, atr = adx(h, l, c, p["adx"])
    out["adx"], out["pdi"], out["mdi"], out["atr"] = a, pdi, mdi, atr
    out["di_diff"] = pdi - mdi
    return out


def indicator_params(cfg) -> dict:
    ip = cfg["indicators"]
    return {"ema": list(ip["ema"]), "rsi": ip["rsi"], "macd": tuple(ip["macd"]), "bb_n": ip["bb_n"],
            "bb_k": ip["bb_k"], "adx": ip["adx"], "vol_span": ip["vol_span"], "warmup": ip["warmup"]}
