"""Unit tests: bar algebra, null-model invariants, Monte-Carlo inference, FDR."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tifals.nulls import models as M  # noqa: E402
from tifals.stats import montecarlo as mc  # noqa: E402


def _ohlc(n=3000, seed=0):
    rng = np.random.default_rng(seed)
    r = rng.standard_t(4, n) * 0.01
    c = 100 * np.exp(np.cumsum(r))
    o = np.r_[c[0], c[:-1]] * np.exp(rng.normal(0, 1e-4, n))
    h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 0.004, n)))
    l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 0.004, n)))
    return o, h, l, c


def test_bar_roundtrip():
    o, h, l, c = _ohlc()
    r, g, u, d = M.bars_from_ohlc(o, h, l, c)
    o2, h2, l2, c2 = M.ohlc_from_bars(c[0], r, g, u, d)
    for a, b in ((o, o2), (h, h2), (l, l2), (c, c2)):
        np.testing.assert_allclose(a[1:], b[1:], rtol=1e-10)


def test_models_valid_ohlc_and_invariants():
    o, h, l, c = _ohlc()
    cal = M.Calibration.from_ohlc(o, h, l, c, fit=True)
    rng = np.random.default_rng(1)
    for m in ["M0", "M1", "M2_L10", "M2_L100", "M3", "M4", "M5"]:
        oo, hh, ll, cc, _ = M.generate(m, cal, c.size, rng, iaaft_max_iter=20)
        assert oo.size == c.size
        assert np.all(ll <= np.minimum(oo, cc) * (1 + 1e-12))
        assert np.all(hh >= np.maximum(oo, cc) * (1 - 1e-12))
        assert np.all(ll > 0)
        if m in ("M1", "M5"):  # exact permutation of the training returns
            np.testing.assert_allclose(np.sort(np.diff(np.log(cc))), np.sort(cal.r), rtol=1e-9, atol=1e-12)


def test_iaaft_preserves_acf():
    rng = np.random.default_rng(3)
    x = np.zeros(20000)
    e = rng.standard_t(4, 20000)
    for t in range(1, x.size):
        x[t] = 0.3 * x[t - 1] + e[t]
    perm, _ = M.iaaft(x, rng, 50)
    y = x[perm]

    def acf(z, k):
        z = z - z.mean()
        return (z[k:] * z[:-k]).sum() / (z * z).sum()
    assert abs(acf(y, 1) - acf(x, 1)) < 0.01
    assert abs(acf(rng.permutation(x), 1)) < 0.05


def test_garch_fit_recovers_parameters():
    rng = np.random.default_rng(5)
    r, _ = M.garch_sim(30000, 0.0, 1e-6, 0.08, 0.0, 0.9, 6.0, 1e-6 / 0.02, rng.standard_t(6.0, 30000))
    p = M.fit_garch(r, asym=False)
    assert abs(p["alpha"] - 0.08) < 0.02 and abs(p["beta"] - 0.9) < 0.03 and abs(p["nu"] - 6) < 1.5


def test_pvalues_uniform_under_null():
    rng = np.random.default_rng(7)
    ps = [mc.mc_pvalue_two_sided(rng.normal(), rng.normal(size=199)) for _ in range(2000)]
    assert abs(np.mean(np.array(ps) < 0.05) - 0.05) < 0.02


def test_bh_by():
    p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216])
    q = mc.bh(p)
    assert np.all(np.diff(q[np.argsort(p)]) >= -1e-12)
    assert np.isclose(q[0], 0.01)
    assert np.all(mc.by(p) >= q)


def test_distance_tests_calibrated_and_powerful():
    rng = np.random.default_rng(11)
    edges = np.linspace(-5, 5, 101)
    null = np.stack([np.histogram(rng.normal(size=2000), edges)[0] for _ in range(200)])
    w = 0.1
    p_same = [mc.distance_tests(np.histogram(rng.normal(size=2000), edges)[0], null, w)["W1"]["p"] for _ in range(200)]
    p_shift = [mc.distance_tests(np.histogram(rng.normal(0.3, 1, size=2000), edges)[0], null, w)["W1"]["p"] for _ in range(20)]
    assert np.mean(np.array(p_same) < 0.05) < 0.09
    assert np.mean(np.array(p_shift) < 0.01) > 0.9
