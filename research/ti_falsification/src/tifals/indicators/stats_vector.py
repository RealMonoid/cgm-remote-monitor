"""Pre-registered indicator events and the statistic vector of Experiments A and C.

`compute_stats` is applied IDENTICALLY to real and synthetic OHLC paths. It returns
(1) a vector of scalar statistics (see STAT_NAMES / stat_meta) and
(2) fixed-bin histograms of ten indicator value distributions (HIST_SPECS), from which
    Wasserstein-1, Kolmogorov-Smirnov and Jensen-Shannon distances are derived.

All event definitions are algorithmic and fixed in advance (config/default.yaml, `events`).
"""
from __future__ import annotations

import numpy as np
from numba import njit

from .core import compute_indicators, rolling_extreme_flags, rolling_rms_lag

# value histograms: name -> (lo, hi); 100 equal bins, values outside are clipped into end bins
HIST_SPECS = {
    "rsi": (0.0, 100.0), "adx": (0.0, 100.0), "di_diff": (-100.0, 100.0),
    "d20": (-15.0, 15.0), "d50": (-30.0, 30.0), "d200": (-60.0, 60.0),
    "pctb": (-1.0, 2.0), "bw_n": (0.0, 40.0), "hist_n": (-4.0, 4.0), "macd_n": (-20.0, 20.0),
}


# ----------------------------------------------------------------------------- kernels
@njit(cache=True)
def spell_stats(mask):
    """Runs of True: (entries per 1000 bars, mean length, p90 length, max length, fraction True)."""
    n = mask.size
    lens = np.empty(n // 2 + 2, np.int64)
    k = 0
    run = 0
    tot = 0
    for i in range(n):
        if mask[i]:
            run += 1
            tot += 1
        elif run > 0:
            lens[k] = run
            k += 1
            run = 0
    if run > 0:
        lens[k] = run
        k += 1
    if k == 0:
        return 0.0, np.nan, np.nan, 0.0, tot / max(n, 1)
    L = np.sort(lens[:k])
    p90 = L[min(k - 1, int(np.ceil(0.9 * k)) - 1)]
    return 1000.0 * k / n, L.mean(), float(p90), float(L[-1]), tot / n


@njit(cache=True)
def sign_changes_per_1000(x):
    prev = 0.0
    cnt = 0
    nv = 0
    for i in range(x.size):
        v = x[i]
        if np.isnan(v):
            continue
        nv += 1
        if v == 0.0:
            continue
        if prev != 0.0 and (v > 0) != (prev > 0):
            cnt += 1
        prev = v
    return 1000.0 * cnt / max(nv, 1)


@njit(cache=True)
def moments(x):
    n = 0
    s = 0.0
    for v in x:
        if not np.isnan(v):
            n += 1
            s += v
    if n < 4:
        return np.nan, np.nan, np.nan, np.nan
    m = s / n
    m2 = 0.0
    m3 = 0.0
    m4 = 0.0
    for v in x:
        if not np.isnan(v):
            d = v - m
            d2 = d * d
            m2 += d2
            m3 += d2 * d
            m4 += d2 * d2
    m2 /= n
    m3 /= n
    m4 /= n
    if m2 <= 0:
        return m, 0.0, 0.0, 0.0
    return m, np.sqrt(m2), m3 / m2 ** 1.5, m4 / (m2 * m2) - 3.0


@njit(cache=True)
def acf(x, lag):
    n = 0
    s = 0.0
    for v in x:
        if not np.isnan(v):
            n += 1
            s += v
    if n <= lag + 2:
        return np.nan
    m = s / n
    num = 0.0
    den = 0.0
    for i in range(x.size):
        if not np.isnan(x[i]):
            den += (x[i] - m) ** 2
            if i >= lag and not np.isnan(x[i - lag]):
                num += (x[i] - m) * (x[i - lag] - m)
    return num / den if den > 0 else np.nan


@njit(cache=True)
def hist_counts(x, lo, hi, nb):
    out = np.zeros(nb, np.int64)
    w = (hi - lo) / nb
    for v in x:
        if np.isnan(v):
            continue
        b = int((v - lo) / w)
        if b < 0:
            b = 0
        elif b >= nb:
            b = nb - 1
        out[b] += 1
    return out


@njit(cache=True)
def transitions(state, k):
    """Transition count matrix of a discrete state sequence (states 0..k-1, -1 = missing)."""
    T = np.zeros((k, k), np.float64)
    for i in range(1, state.size):
        a = state[i - 1]
        b = state[i]
        if a >= 0 and b >= 0:
            T[a, b] += 1.0
    return T


@njit(cache=True)
def followthrough(event, fwd, sign):
    """Share of events whose forward return has the 'expected' sign (+1 up / -1 down).
    sign may be an array of per-event expected signs. Returns (n_events, success rate)."""
    k = 0
    s = 0
    for i in range(event.size):
        if event[i] and not np.isnan(fwd[i]):
            k += 1
            if fwd[i] * sign[i] > 0:
                s += 1
    return k, (s / k if k > 0 else np.nan)


@njit(cache=True)
def hold_after_touch(touch, side, horizon):
    """P(side[t+1..t+horizon] all True | touch[t]). side = closes remain on the touched side."""
    k = 0
    s = 0
    n = touch.size
    for i in range(n - horizon):
        if touch[i]:
            k += 1
            ok = True
            for j in range(1, horizon + 1):
                if not side[i + j]:
                    ok = False
                    break
            if ok:
                s += 1
    return k, (s / k if k > 0 else np.nan)


@njit(cache=True)
def prob_within(event, target, horizon):
    """P(target occurs in (t, t+horizon] | event[t])."""
    k = 0
    s = 0
    n = event.size
    for i in range(n - horizon):
        if event[i]:
            k += 1
            for j in range(1, horizon + 1):
                if target[i + j]:
                    s += 1
                    break
    return (s / k if k > 0 else np.nan)


def _entropy(p):
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


def _trans_entropy(state, k):
    T = transitions(state, k)
    tot = T.sum()
    if tot == 0:
        return np.full((k, k), np.nan), np.nan, np.nan
    pm = T.sum(axis=1) / tot
    P = np.divide(T, T.sum(axis=1, keepdims=True), out=np.full_like(T, np.nan), where=T.sum(axis=1, keepdims=True) > 0)
    hrate = 0.0
    for a in range(k):
        if pm[a] > 0:
            row = P[a][P[a] > 0]
            hrate -= pm[a] * float((row * np.log2(row)).sum())
    return P, _entropy(pm), hrate


def _cross_up(x, thr):
    e = np.zeros(x.size, bool)
    e[1:] = (x[1:] > thr) & (x[:-1] <= thr)
    return e


def _cross_down(x, thr):
    e = np.zeros(x.size, bool)
    e[1:] = (x[1:] < thr) & (x[:-1] >= thr)
    return e


def _sign_change_up(x):
    e = np.zeros(x.size, bool)
    e[1:] = (x[1:] > 0) & (x[:-1] <= 0)
    return e


def _sign_change_down(x):
    e = np.zeros(x.size, bool)
    e[1:] = (x[1:] < 0) & (x[:-1] >= 0)
    return e


def _q_from_hist(counts, lo, hi, q):
    cdf = np.cumsum(counts) / counts.sum()
    edges = np.linspace(lo, hi, counts.size + 1)
    i = int(np.searchsorted(cdf, q))
    i = min(i, counts.size - 1)
    c0 = cdf[i - 1] if i > 0 else 0.0
    frac = (q - c0) / (cdf[i] - c0) if cdf[i] > c0 else 0.5
    return float(edges[i] + frac * (edges[i + 1] - edges[i]))


# ----------------------------------------------------------------------------- main
def compute_stats(o, h, l, c, p: dict, ev: dict, return_indicators: bool = False):
    ind = compute_indicators(o, h, l, c, p)
    W = p["warmup"]
    S: dict[str, float] = {}
    sl = slice(W, None)
    cc = c[sl]
    hh = h[sl]
    ll = l[sl]
    n = cc.size
    lc = np.log(cc)
    H = ev["signal_followthrough"]
    fwd = np.full(n, np.nan)
    fwd[:-H] = lc[H:] - lc[:-H]

    # ---------------- EMA
    E = {k: ind[f"ema{k}"][sl] for k in p["ema"]}
    for k in p["ema"]:
        d = ind[f"d{k}"][sl]
        m, sd, sk, ku = moments(d)
        S[f"ema{k}_dist_mean"], S[f"ema{k}_dist_sd"], S[f"ema{k}_dist_skew"], S[f"ema{k}_dist_kurt"] = m, sd, sk, ku
        S[f"ema{k}_dist_acf1"] = acf(d, 1)
        S[f"ema{k}_dist_acf10"] = acf(d, 10)
        S[f"ema{k}_dist_acf50"] = acf(d, 50)
        above = cc > E[k]
        S[f"ema{k}_cross_rate"] = sign_changes_per_1000(cc - E[k])
        _, mu_a, p90_a, mx_a, fr_a = spell_stats(above)
        _, mu_b, p90_b, mx_b, _ = spell_stats(~above)
        S[f"ema{k}_frac_above"] = fr_a
        S[f"ema{k}_spell_mean"] = 0.5 * (mu_a + mu_b)
        S[f"ema{k}_spell_p90"] = max(p90_a, p90_b)
        S[f"ema{k}_spell_max"] = max(mx_a, mx_b)
        slope = ind[f"slope{k}"][sl]
        S[f"ema{k}_slope_sd"] = moments(slope)[1]
        # NB: sign(EMA slope) == sign(C - EMA) identically, so slope turns == price crosses (not repeated)
        if k in (20, 50):
            # "support": previous close above, bar low pierces the EMA, bar closes above it
            prev_above = np.zeros(n, bool)
            prev_above[1:] = above[:-1]
            sup = prev_above & (ll <= E[k]) & above
            prev_below = np.zeros(n, bool)
            prev_below[1:] = ~above[:-1]
            res = prev_below & (hh >= E[k]) & ~above
            k1, s1 = hold_after_touch(sup, above, ev["support_touch_horizon"])
            k2, s2 = hold_after_touch(res, ~above, ev["support_touch_horizon"])
            S[f"ema{k}_sr_touch_rate"] = 1000.0 * (k1 + k2) / n
            S[f"ema{k}_sr_hold_prob"] = (s1 * k1 + s2 * k2) / (k1 + k2) if (k1 + k2) > 0 else np.nan
    for a_, b_ in ((20, 50), (50, 200)):
        diff = E[a_] - E[b_]
        S[f"ema{a_}_{b_}_cross_rate"] = sign_changes_per_1000(diff)
        _, mu1, p1, _, _ = spell_stats(diff > 0)
        _, mu2, p2, _, _ = spell_stats(diff < 0)
        S[f"ema{a_}_{b_}_spell_mean"] = 0.5 * (mu1 + mu2)
        S[f"ema{a_}_{b_}_spell_p90"] = max(p1, p2)
    e20, e50, e200 = E[20], E[50], E[200]
    bull = (cc > e20) & (e20 > e50) & (e50 > e200)
    bear = (cc < e20) & (e20 < e50) & (e50 < e200)
    S["trend_align_frac_bull"] = float(bull.mean())
    S["trend_align_frac_bear"] = float(bear.mean())
    r_a, mu_a, p90_a, mx_a, _ = spell_stats(bull | bear)
    S["trend_align_entry_rate"] = r_a
    S["trend_align_spell_mean"] = mu_a
    S["trend_align_spell_p90"] = p90_a
    S["trend_align_spell_max"] = mx_a
    gold = _sign_change_up(e20 - e50)
    S["sig_ema_golden_success"] = followthrough(gold, fwd, np.ones(n))[1]

    # ---------------- RSI
    R = ind["rsi"][sl]
    m, sd, sk, ku = moments(R)
    S["rsi_mean"], S["rsi_sd"], S["rsi_skew"], S["rsi_kurt"] = m, sd, sk, ku
    hr = hist_counts(R, 0.0, 100.0, 1000)
    for q in (0.01, 0.05, 0.95, 0.99):
        S[f"rsi_q{int(q * 100):02d}"] = _q_from_hist(hr, 0.0, 100.0, q)
    lo_, hi_ = ev["rsi_low"], ev["rsi_high"]
    low = R < lo_
    high = R > hi_
    rl, ml, _, xl, fl = spell_stats(low)
    rh, mh, _, xh, fh = spell_stats(high)
    S["rsi_frac_low"], S["rsi_frac_high"] = fl, fh
    S["rsi_low_entry_rate"], S["rsi_high_entry_rate"] = rl, rh
    S["rsi_low_spell_mean"], S["rsi_high_spell_mean"] = ml, mh
    S["rsi_low_spell_max"], S["rsi_high_spell_max"] = xl, xh
    exit_low = _cross_up(R, lo_)
    exit_high = _cross_down(R, hi_)
    S["rsi_low_reentry_prob10"] = prob_within(exit_low, low, 10)
    S["rsi_high_reentry_prob10"] = prob_within(exit_high, high, 10)
    S["rsi_low_to_mid_prob20"] = prob_within(exit_low, R >= 50.0, 20)
    S["rsi_high_to_mid_prob20"] = prob_within(exit_high, R <= 50.0, 20)
    for lag in (1, 5, 20):
        S[f"rsi_acf{lag}"] = acf(R, lag)
    st3 = np.where(np.isnan(R), -1, np.where(low, 0, np.where(high, 2, 1))).astype(np.int64)
    P, H3, Hr3 = _trans_entropy(st3, 3)
    S["rsi_p_low_low"], S["rsi_p_high_high"] = P[0, 0], P[2, 2]
    S["rsi_p_mid_low"], S["rsi_p_mid_high"] = P[1, 0], P[1, 2]
    S["rsi_entropy3"], S["rsi_entropy_rate3"] = H3, Hr3
    st10 = np.where(np.isnan(R), -1, np.minimum(np.nan_to_num(R) // 10, 9)).astype(np.int64)
    _, H10, Hr10 = _trans_entropy(st10, 10)
    S["rsi_entropy10"], S["rsi_entropy_rate10"] = H10, Hr10
    S["sig_rsi_oversold_success"] = followthrough(exit_low, fwd, np.ones(n))[1]
    S["sig_rsi_overbought_success"] = followthrough(exit_high, fwd, -np.ones(n))[1]

    # ---------------- MACD
    hist = ind["hist_n"][sl]
    line = ind["macd_n"][sl]
    m, sd, sk, ku = moments(hist)
    S["macd_hist_sd"], S["macd_hist_skew"], S["macd_hist_kurt"] = sd, sk, ku
    S["macd_hist_acf1"], S["macd_hist_acf5"] = acf(hist, 1), acf(hist, 5)
    m, sd, sk, ku = moments(line)
    S["macd_line_sd"], S["macd_line_kurt"] = sd, ku
    S["macd_signal_cross_rate"] = sign_changes_per_1000(hist)  # identical to histogram sign changes
    _, mu1, p1, _, _ = spell_stats(hist > 0)
    _, mu2, p2, _, _ = spell_stats(hist < 0)
    S["macd_signal_spell_mean"] = 0.5 * (mu1 + mu2)
    S["macd_signal_spell_p90"] = max(p1, p2)
    S["macd_zero_cross_rate"] = sign_changes_per_1000(line)
    _, mu1, p1, _, _ = spell_stats(line > 0)
    _, mu2, p2, _, _ = spell_stats(line < 0)
    S["macd_zero_spell_mean"] = 0.5 * (mu1 + mu2)
    rms = rolling_rms_lag(ind["hist_n"], ev["macd_extreme_window"])[sl]
    extreme = np.abs(hist) > ev["macd_extreme_z"] * rms
    rx, mx_, _, _, fx = spell_stats(extreme)
    S["macd_hist_extreme_rate"], S["macd_hist_extreme_frac"], S["macd_hist_extreme_spell_mean"] = rx, fx, mx_
    dh = np.full(n, np.nan)
    dh[1:] = np.diff(hist)
    S["macd_hist_turn_rate"] = sign_changes_per_1000(dh)
    bull_x = _sign_change_up(hist)
    S["sig_macd_bull_cross_success"] = followthrough(bull_x, fwd, np.ones(n))[1]
    S["sig_macd_bear_cross_success"] = followthrough(_sign_change_down(hist), fwd, -np.ones(n))[1]

    # ---------------- Bollinger
    pb = ind["pctb"][sl]
    bw = ind["bw_n"][sl]
    up = ind["bb_up"][sl]
    lo = ind["bb_lo"][sl]
    m, sd, sk, ku = moments(pb)
    S["bb_pctb_mean"], S["bb_pctb_sd"], S["bb_pctb_kurt"] = m, sd, ku
    hp = hist_counts(pb, -1.0, 2.0, 1500)
    S["bb_pctb_q01"], S["bb_pctb_q99"] = _q_from_hist(hp, -1, 2, 0.01), _q_from_hist(hp, -1, 2, 0.99)
    above = cc > up
    below = cc < lo
    ra, ma, _, _, fa = spell_stats(above)
    rb, mb, _, _, fb = spell_stats(below)
    S["bb_frac_above"], S["bb_frac_below"] = fa, fb
    S["bb_break_upper_rate"], S["bb_break_lower_rate"] = ra, rb
    S["bb_outside_spell_mean"] = np.nanmean([ma, mb])
    S["bb_touch_upper_rate"] = 1000.0 * float(np.mean(hh >= up))
    S["bb_touch_lower_rate"] = 1000.0 * float(np.mean(ll <= lo))
    inside = (~above) & (~below)
    br_up = np.zeros(n, bool)
    br_up[1:] = above[1:] & ~above[:-1]
    br_lo = np.zeros(n, bool)
    br_lo[1:] = below[1:] & ~below[:-1]
    S["bb_reinside_prob5"] = prob_within(br_up | br_lo, inside, 5)
    m, sd, _, _ = moments(bw)
    S["bb_bw_mean"], S["bb_bw_cv"] = m, sd / m if m else np.nan
    lbw = np.log(np.where(bw > 0, bw, np.nan))
    S["bb_logbw_acf1"], S["bb_logbw_acf20"] = acf(lbw, 1), acf(lbw, 20)
    S["bb_pctb_acf1"], S["bb_pctb_acf5"] = acf(pb, 1), acf(pb, 5)
    bw_raw = (ind["bb_up"] - ind["bb_lo"]) / ind["bb_mid"]
    sq, ex = rolling_extreme_flags(bw_raw, ev["bb_squeeze_lookback"])
    sq, ex = sq[sl], ex[sl]
    S["bb_squeeze_rate"] = 1000.0 * float(sq.mean())
    S["bb_expansion_rate"] = 1000.0 * float(ex.mean())
    S["bb_squeeze_breakout_prob20"] = prob_within(sq, above | below, 20)
    S["sig_bb_breakout_up_success"] = followthrough(br_up, fwd, np.ones(n))[1]
    S["sig_bb_meanrev_lower_success"] = followthrough(br_lo, fwd, np.ones(n))[1]

    # ---------------- ADX
    A = ind["adx"][sl]
    dd = ind["di_diff"][sl]
    m, sd, sk, ku = moments(A)
    S["adx_mean"], S["adx_sd"], S["adx_skew"] = m, sd, sk
    ha = hist_counts(A, 0.0, 100.0, 1000)
    S["adx_q05"], S["adx_q95"] = _q_from_hist(ha, 0, 100, 0.05), _q_from_hist(ha, 0, 100, 0.95)
    tr = A > ev["adx_trend"]
    nt = A < ev["adx_notrend"]
    rt, mt, pt, xt, ft = spell_stats(tr)
    _, mn, _, _, fn = spell_stats(nt)
    S["adx_frac_trend"], S["adx_frac_notrend"] = ft, fn
    S["adx_trend_entry_rate"], S["adx_trend_spell_mean"] = rt, mt
    S["adx_trend_spell_p90"], S["adx_trend_spell_max"] = pt, xt
    S["adx_notrend_spell_mean"] = mn
    dA = np.full(n, np.nan)
    dA[1:] = np.diff(A)
    rising = dA > 0
    _, mr, _, _, frr = spell_stats(rising)
    S["adx_rising_frac"], S["adx_rise_spell_mean"] = frr, mr
    S["adx_turn_rate"] = sign_changes_per_1000(dA)
    for lag in (1, 10, 50):
        S[f"adx_acf{lag}"] = acf(A, lag)
    st = np.where(np.isnan(A), -1, np.where(nt, 0, np.where(tr, 2, 1))).astype(np.int64)
    P, H3, Hr3 = _trans_entropy(st, 3)
    S["adx_p_trend_trend"], S["adx_p_notrend_notrend"] = P[2, 2], P[0, 0]
    S["adx_entropy3"], S["adx_entropy_rate3"] = H3, Hr3
    S["adx_di_cross_rate"] = sign_changes_per_1000(dd)
    _, mu1, _, _, _ = spell_stats(dd > 0)
    _, mu2, _, _, _ = spell_stats(dd < 0)
    S["adx_di_spell_mean"] = 0.5 * (mu1 + mu2)
    ent = _cross_up(A, ev["adx_trend"])
    S["sig_adx_trend_follow_success"] = followthrough(ent, fwd, np.sign(np.nan_to_num(dd)))[1]

    vals = np.array([S[k] for k in STAT_NAMES_CACHE.setdefault("names", list(S.keys()))], dtype=np.float64)
    if STAT_NAMES_CACHE["names"] != list(S.keys()):
        raise RuntimeError("statistic order changed")
    hists = np.stack([hist_counts(ind[k][sl], lo_, hi_, 100) for k, (lo_, hi_) in HIST_SPECS.items()])
    if return_indicators:
        return vals, hists, ind
    return vals, hists


STAT_NAMES_CACHE: dict = {}


def stat_names(p: dict, ev: dict) -> list[str]:
    if "names" not in STAT_NAMES_CACHE:
        rng = np.random.default_rng(0)
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 2000)))
        compute_stats(c, c * 1.002, c * 0.998, c, p, ev)
    return STAT_NAMES_CACHE["names"]


def family_of(name: str) -> str:
    if name.startswith("sig_"):
        return name.split("_")[1].upper().replace("EMA", "EMA")
    for f in ("ema", "trend", "rsi", "macd", "bb", "adx"):
        if name.startswith(f):
            return {"trend": "EMA"}.get(f, f.upper())
    return "OTHER"


def stat_meta(name: str) -> dict:
    """Signal type, statistic kind and pre-specified equivalence margin (for the power category)."""
    fam = family_of(name)
    if name.startswith("sig_"):
        kind, mtype, margin = "signal_success", "abs", 0.03
    elif "acf" in name:
        kind, mtype, margin = "autocorrelation", "abs", 0.05
    elif "_p_" in name or name.endswith("prob") or "prob" in name:
        kind, mtype, margin = "transition_probability", "abs", 0.05
    elif "entropy" in name:
        kind, mtype, margin = "entropy", "rel", 0.05
    elif "spell" in name:
        kind, mtype, margin = "duration", "rel", 0.2
    elif "rate" in name:
        kind, mtype, margin = "event_frequency", "rel", 0.2
    elif "frac" in name:
        kind, mtype, margin = "state_frequency", "rel", 0.2
    elif name.startswith(("rsi_q", "adx_q", "rsi_mean", "adx_mean")):
        kind, mtype, margin = "distribution_location", "abs", 2.0
    elif name.endswith("_skew"):
        kind, mtype, margin = "distribution_shape", "abs", 0.2
    elif name.endswith("_kurt"):
        kind, mtype, margin = "distribution_shape", "abs", 0.5
    elif name.endswith(("_sd", "_cv", "bw_mean")):
        kind, mtype, margin = "distribution_scale", "rel", 0.1
    elif "pctb" in name:
        kind, mtype, margin = "distribution_location", "abs", 0.05
    elif "dist_mean" in name:
        kind, mtype, margin = "distribution_location", "abs", 0.25
    else:
        kind, mtype, margin = "other", "rel", 0.2
    return {"family": fam, "kind": kind, "margin_type": mtype, "margin": margin}
