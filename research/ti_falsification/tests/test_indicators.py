"""Indicator implementations vs. the TA-Lib reference (and the `ta` library as a secondary check)."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tifals.indicators import core  # noqa: E402

talib = pytest.importorskip("talib")


def _ohlc(n=5000, seed=1):
    rng = np.random.default_rng(seed)
    r = rng.standard_t(4, n) * 0.01
    c = 100 * np.exp(np.cumsum(r))
    o = np.r_[c[0], c[:-1]] * np.exp(rng.normal(0, 0.0005, n))
    h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 0.004, n)))
    l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 0.004, n)))
    return o, h, l, c


def _close(a, b, start, rtol=1e-9, atol=1e-9):
    a, b = a[start:], b[start:]
    assert np.isnan(a).sum() == 0 and np.isnan(b).sum() == 0
    np.testing.assert_allclose(a, b, rtol=rtol, atol=atol)


@pytest.mark.parametrize("n", [20, 50, 200])
def test_ema(n):
    _, _, _, c = _ohlc()
    ref = talib.EMA(c, n)
    mine = core.ema(c, n)
    assert np.array_equal(np.isnan(ref), np.isnan(mine))
    _close(mine, ref, n - 1)


def test_rsi():
    _, _, _, c = _ohlc()
    ref = talib.RSI(c, 14)
    mine = core.rsi(c, 14)
    assert np.array_equal(np.isnan(ref), np.isnan(mine))
    _close(mine, ref, 14)


def test_macd_after_warmup():
    _, _, _, c = _ohlc()
    m, s, h = talib.MACD(c, 12, 26, 9)
    mm, ss, hh = core.macd(c, 12, 26, 9)
    # TA-Lib aligns the start-up of the fast EMA differently; differences decay geometrically
    _close(mm, m, 400, rtol=1e-7, atol=1e-9)
    _close(ss, s, 400, rtol=1e-7, atol=1e-9)
    _close(hh, h, 400, rtol=1e-6, atol=1e-8)


def test_bollinger():
    _, _, _, c = _ohlc()
    u, m, lo = talib.BBANDS(c, 20, 2.0, 2.0, 0)
    mid, up, low = core.bollinger(c, 20, 2.0)
    _close(mid, m, 19, rtol=1e-10)
    _close(up, u, 19, rtol=1e-8)
    _close(low, lo, 19, rtol=1e-8)


def test_adx_and_di():
    _, h, l, c = _ohlc()
    a, p, m, atr = core.adx(h, l, c, 14)
    _close(a, talib.ADX(h, l, c, 14), 27, rtol=1e-8)
    _close(p, talib.PLUS_DI(h, l, c, 14), 14, rtol=1e-8)
    _close(m, talib.MINUS_DI(h, l, c, 14), 14, rtol=1e-8)
    # TA-Lib ATR is seeded with an SMA instead of the Wilder sum/n; compare after warm-up
    _close(atr, talib.ATR(h, l, c, 14), 300, rtol=1e-6)


def test_secondary_reference_ta_library():
    ta = pytest.importorskip("ta")
    import pandas as pd
    _, h, l, c = _ohlc()
    s = pd.Series(c)
    _close(core.rsi(c, 14), ta.momentum.RSIIndicator(s, 14).rsi().to_numpy(), 500, rtol=1e-6)
    _close(core.ema(c, 50), ta.trend.EMAIndicator(s, 50).ema_indicator().to_numpy(), 1000, rtol=1e-6)


def test_no_lookahead():
    """Changing future values must not change past indicator values."""
    o, h, l, c = _ohlc(3000)
    p = {"ema": [20, 50, 200], "rsi": 14, "macd": (12, 26, 9), "bb_n": 20, "bb_k": 2.0, "adx": 14, "vol_span": 100}
    full = core.compute_indicators(o, h, l, c, p)
    k = 2000
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))
    c2[k:] *= 1.5; h2[k:] *= 1.5; l2[k:] *= 1.5; o2[k:] *= 1.5
    part = core.compute_indicators(o2, h2, l2, c2, p)
    for key in full:
        a, b = full[key][:k], part[key][:k]
        assert np.allclose(a, b, equal_nan=True), key


def test_rolling_extreme_flags():
    x = np.array([5, 4, 3, 6, 7, 2, 8], float)
    lo, hi = core.rolling_extreme_flags(x, 3)
    # window of previous 3 values
    assert list(lo) == [False, False, False, False, False, True, False]
    assert list(hi) == [False, False, False, True, True, False, True]
