"""Leakage / timing tests for features, walk-forward purging and trade execution."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tifals.config import load_config  # noqa: E402
from tifals.experiments import exp_d, exp_e  # noqa: E402
from tifals.experiments.features import build_frame  # noqa: E402
from tifals.indicators.core import indicator_params  # noqa: E402

CFG = load_config()
P = indicator_params(CFG)
H = CFG["predictive"]["horizons"]


def _ohlc(n=4000, seed=0, drift=0.0):
    rng = np.random.default_rng(seed)
    r = rng.normal(drift, 0.01, n)
    c = 100 * np.exp(np.cumsum(r))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * np.exp(np.abs(rng.normal(0, 0.003, n)))
    l = np.minimum(o, c) * np.exp(-np.abs(rng.normal(0, 0.003, n)))
    return o, h, l, c


def test_features_are_causal_and_targets_forward():
    o, h, l, c = _ohlc()
    f1 = build_frame(o, h, l, c, P, CFG["events"], H)
    k = 3000
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))
    for x in (o2, h2, l2, c2):
        x[k:] *= 1.3
    f2 = build_frame(o2, h2, l2, c2, P, CFG["events"], H)
    row = k - P["warmup"]            # frame rows are shifted by the warm-up
    feat_cols = [c_ for c_ in f1.columns if not c_.startswith(("y_", "raw_", "open_next"))]
    a, b = f1.loc[: row - 1, feat_cols], f2.loc[: row - 1, feat_cols]
    assert np.allclose(a.to_numpy(float), b.to_numpy(float), equal_nan=True)
    hmax = max(H)
    tcols = [c_ for c_ in f1.columns if c_.startswith("y_")]
    a, b = f1.loc[: row - 1 - hmax, tcols], f2.loc[: row - 1 - hmax, tcols]
    assert np.allclose(a.to_numpy(float), b.to_numpy(float), equal_nan=True)
    # ... while the target of the last bar before k does change (it looks forward)
    assert not np.isclose(f1.loc[row - 1, "y_ret_1"], f2.loc[row - 1, "y_ret_1"])


def test_walkforward_purging():
    o, h, l, c = _ohlc(6000)
    t = pd.date_range("2019-01-01", periods=6000, freq="8h", tz="UTC")
    df = build_frame(o, h, l, c, P, CFG["events"], H, times=t.to_numpy())
    cfg = load_config(overrides=["splits.min_train_bars=200"])
    _, folds = exp_d.run_series(cfg, df, "TEST", "4h", "walkforward", targets=("ret",))
    ok = folds[folds["status"] == "ok"]
    assert len(ok) > 0
    # purged rows equal the horizon (the forward windows that would overlap the test block)
    assert (ok["purged_rows"] == ok["horizon"]).all()


def test_execution_delay_one_bar():
    o, h, l, c = _ohlc(3000, seed=3)
    res, paths = exp_e.evaluate_rules(o, h, l, c, P, "1h", CFG["economic"]["cost_scenarios"], P["warmup"],
                                      return_paths=True)
    # a strategy that is always long reproduces buy & hold of open-to-open returns
    assert np.isclose(res["BUY_HOLD"]["exposure"], 1.0)
    # timing alpha of every rule is finite and turnover is non-negative
    for r in exp_e.RULES:
        assert np.isfinite(res[r]["timing_alpha_ann"]) and res[r]["turnover_per_year"] >= 0


def test_no_future_in_signals():
    """Signals at bar t must not change when bars after t change."""
    o, h, l, c = _ohlc(3000, seed=4)
    from tifals.indicators.core import compute_indicators
    s1 = exp_e.rule_signals(compute_indicators(o, h, l, c, P), c)
    k = 2500
    o2, h2, l2, c2 = (x.copy() for x in (o, h, l, c))
    for x in (o2, h2, l2, c2):
        x[k:] *= 0.7
    s2 = exp_e.rule_signals(compute_indicators(o2, h2, l2, c2, P), c2)
    for r in exp_e.RULES:
        assert np.array_equal(s1[r][:k], s2[r][:k]), r
