"""Experiment D - out-of-sample validation (walk-forward with purging and embargo + final holdout).

Expanding-window walk-forward: for every test year Y the models are trained on all rows before
Y, after PURGING the last h training rows whose forward target window would overlap the test
period (and an EMBARGO of h rows after any test block if later data were used for training).
Feature scaling, one-hot encodings and model parameters are fitted on training rows only.
No hyper-parameters are tuned (ridge alpha fixed in config).

Models (ridge regression on standardised features; the sign target uses a linear probability
model so that every comparison is a nested MSPE/Brier comparison):
  B0         intercept only (training mean / base rate)
  BENCH      simple benchmark: past return, cumulative returns (5/20/50), volatility (HAR-type)
  IND_<fam>  one indicator family alone
  BENCH+<fam>, BENCH+ALL
  RICH       50 lagged standardised returns + 20 lagged log ranges + BENCH (proxy for the raw
             input data of the indicators; Data-Processing-Inequality reference)
  RICH+ALL
Tests: Clark-West (2007) MSPE-adjusted statistic for nested models with Newey-West variance
(lag = h), one-sided.
"""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd
from numba import njit
from scipy.stats import norm

from ..config import Config
from .features import BENCHMARK_FEATURES, DISCRETE_FEATURES, INDICATOR_FEATURES

log = logging.getLogger("tifals.expD")

TARGETS_DEFAULT = ("ret", "sign", "absret", "rv")
RICH_FEATURES = [f"rlag{k}" for k in range(50)] + [f"rnglag{k}" for k in range(20)]


def design_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Numeric design matrix with one-hot discrete states; returns (X, column groups)."""
    cols, groups = {}, {}
    for fam, fs in INDICATOR_FEATURES.items():
        g = []
        for f in fs:
            if f in DISCRETE_FEATURES:
                k = DISCRETE_FEATURES[f]
                for lev in range(1, k):
                    name = f"{f}={lev}"
                    cols[name] = (df[f].to_numpy() == lev).astype(float)
                    g.append(name)
            else:
                cols[f] = df[f].to_numpy(float)
                g.append(f)
        groups[fam] = g
    for f in BENCHMARK_FEATURES:
        cols[f] = df[f].to_numpy(float)
    groups["BENCH"] = list(BENCHMARK_FEATURES)
    for f in RICH_FEATURES:
        cols[f] = df[f].to_numpy(float)
    groups["RICH"] = list(RICH_FEATURES)
    return pd.DataFrame(cols), groups


def model_sets(groups: dict) -> dict[str, list[str]]:
    fams = list(INDICATOR_FEATURES)
    allind = [c for f in fams for c in groups[f]]
    sets = {"B0": [], "BENCH": groups["BENCH"]}
    for f in fams:
        sets[f"IND_{f}"] = groups[f]
        sets[f"BENCH+{f}"] = groups["BENCH"] + groups[f]
    sets["IND_ALL"] = allind
    sets["BENCH+ALL"] = groups["BENCH"] + allind
    sets["RICH"] = groups["RICH"] + groups["BENCH"]
    sets["RICH+ALL"] = groups["RICH"] + groups["BENCH"] + allind
    return sets


# nested comparisons (restricted, unrestricted)
def comparisons() -> list[tuple[str, str, str]]:
    fams = list(INDICATOR_FEATURES)
    out = [("IND_" + f, "B0", "IND_" + f) for f in fams] + [("IND_ALL", "B0", "IND_ALL")]
    out += [("BENCH+" + f, "BENCH", "BENCH+" + f) for f in fams] + [("BENCH+ALL", "BENCH", "BENCH+ALL")]
    out += [("BENCH", "B0", "BENCH"), ("RICH", "B0", "RICH"), ("RICH+ALL", "RICH", "RICH+ALL")]
    return out


def _ridge_fit_predict_reference(Xtr, ytr, Xte, alpha):
    mu = Xtr.mean(axis=0)
    sd = Xtr.std(axis=0)
    sd[sd == 0] = 1.0
    A = (Xtr - mu) / sd
    B = (Xte - mu) / sd
    ym = ytr.mean()
    G = A.T @ A + alpha * np.eye(A.shape[1])
    w = np.linalg.solve(G, A.T @ (ytr - ym))
    return ym + B @ w


@njit(cache=True)
def nw_mean_t(f, lag):
    n = f.size
    m = f.mean()
    u = f - m
    s = (u * u).sum()
    for L in range(1, lag + 1):
        w = 1.0 - L / (lag + 1.0)
        s += 2.0 * w * (u[L:] * u[:-L]).sum()
    se = np.sqrt(max(s, 1e-300) / n) / np.sqrt(n)
    return m / se


def delta_r2_ci(y, f_restricted, f_unrestricted, f_b0, lag, z=1.96):
    """95% HAC confidence interval of the realised OOS Delta R^2 = (SSE_r - SSE_u) / SSE_B0."""
    d = (y - f_restricted) ** 2 - (y - f_unrestricted) ** 2
    sse0 = np.sum((y - f_b0) ** 2)
    m = d.mean()
    t = nw_mean_t(d, max(1, lag))
    se = abs(m / t) if t != 0 and np.isfinite(t) else np.nan
    k = d.size / sse0 if sse0 > 0 else np.nan
    return float((m - z * se) * k), float((m + z * se) * k)


def clark_west(y, f_restricted, f_unrestricted, lag):
    e1 = y - f_restricted
    e2 = y - f_unrestricted
    adj = e1 ** 2 - (e2 ** 2 - (f_restricted - f_unrestricted) ** 2)
    t = nw_mean_t(adj, max(1, lag))
    return float(t), float(norm.sf(t))


def auc(y, s):
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(s.size)
    ranks[order] = np.arange(1, s.size + 1)
    n1 = y.sum()
    n0 = y.size - n1
    if n1 == 0 or n0 == 0:
        return np.nan
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def folds_for(df: pd.DataFrame, cfg: Config, sym: str, mode: str):
    """Yield (fold_name, train_mask, test_mask). mode: 'walkforward' or 'holdout'."""
    n = len(df)
    if sym.startswith("CTRL"):
        if mode == "holdout":
            cut = int(0.8 * n)
            yield "holdout", np.arange(n) < cut, np.arange(n) >= cut
        else:
            edges = np.linspace(0.4, 0.8, 5)
            for i in range(4):
                a, b = int(edges[i] * n), int(edges[i + 1] * n)
                yield f"block{i + 1}", np.arange(n) < a, (np.arange(n) >= a) & (np.arange(n) < b)
        return
    t = pd.to_datetime(df["time"], utc=True)
    if mode == "holdout":
        cut = pd.Timestamp(cfg["splits"]["valid_end"], tz="UTC")
        yield "holdout", (t < cut).to_numpy(), (t >= cut).to_numpy()
        return
    for y in cfg["splits"]["walk_forward_test_years"]:
        a = pd.Timestamp(f"{y}-01-01", tz="UTC")
        b = pd.Timestamp(f"{y + 1}-01-01", tz="UTC")
        yield str(y), (t < a).to_numpy(), ((t >= a) & (t < b)).to_numpy()


def run_series(cfg: Config, df: pd.DataFrame, sym: str, tf: str, mode: str,
               extra: dict[str, list[str]] | None = None, sets_override: dict | None = None,
               comps_override: list | None = None, targets: tuple = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """extra: additional feature groups {group: [df columns]} (Experiment F)."""
    pc = cfg["predictive"]
    X, groups = design_columns(df)
    for g, cols in (extra or {}).items():
        for c in cols:
            X[c] = df[c].to_numpy(float)
        groups[g] = list(cols)
    sets = model_sets(groups) if sets_override is None else sets_override(groups)
    comps = comparisons() if comps_override is None else comps_override
    TARGET_LIST = targets or TARGETS_DEFAULT
    colidx = {c: i for i, c in enumerate(X.columns)}
    Xall = X.to_numpy(float)
    valid = np.isfinite(Xall).all(axis=1)
    orig = np.where(valid)[0]                    # cleaned row -> original row
    Xc = np.ascontiguousarray(Xall[valid])
    del Xall
    alpha = pc["ridge_alpha"]
    preds_store, fold_rows = [], []
    folds = list(folds_for(df, cfg, sym, mode))
    for h in pc["horizons"]:
        Ys = {tgt: df[f"y_{tgt}_{h}"].to_numpy(float)[valid] for tgt in TARGET_LIST}
        P = {tgt: {k: [] for k in sets} for tgt in TARGET_LIST}
        Yo = {tgt: [] for tgt in TARGET_LIST}
        Fo = {tgt: [] for tgt in TARGET_LIST}
        for fname, tr, te in folds:
            te_pos = np.where(te[orig])[0]
            if te_pos.size == 0:
                continue
            first_test_orig = orig[te_pos[0]]
            # purge: training rows whose forward window (t+1..t+h) reaches the test block
            a = int(np.searchsorted(orig, first_test_orig - h, side="left"))
            a = min(a, int(np.where(tr[orig])[0][-1]) + 1 if tr[orig].any() else 0)
            b0, b1 = int(te_pos[0]), int(te_pos[-1]) + 1
            ok_y = np.isfinite(Ys[TARGET_LIST[0]][b0:b1])
            b1 = b0 + int(np.where(ok_y)[0][-1]) + 1 if ok_y.any() else b0
            n_tr, n_te = a, b1 - b0
            status = "ok" if (n_tr >= cfg["splits"]["min_train_bars"] and n_te >= 50) else "skipped"
            fold_rows.append({"asset": sym, "timeframe": tf, "mode": mode, "fold": fname, "horizon": h,
                              "status": status, "n_train": n_tr, "n_test": n_te,
                              "purged_rows": int(np.sum(tr[orig]) - a)})
            if status != "ok":
                continue
            Xtr = Xc[:a]
            Xte = Xc[b0:b1]
            G = Xtr.T @ Xtr
            s = Xtr.sum(axis=0)
            for tgt in TARGET_LIST:
                y = Ys[tgt]
                ytr = y[:a]
                ym = ytr.mean()
                Xy = Xtr.T @ ytr
                Yo[tgt].append(y[b0:b1])
                Fo[tgt].append(np.full(n_te, fname, dtype=object))
                for name, cs in sets.items():
                    if not cs:
                        P[tgt][name].append(np.full(n_te, ym))
                        continue
                    ci = np.array([colidx[c] for c in cs])
                    mu = s[ci] / a
                    cov = G[np.ix_(ci, ci)] / a - np.outer(mu, mu)
                    sd = np.sqrt(np.maximum(np.diag(cov), 0))
                    sd[sd == 0] = 1.0
                    C = cov / np.outer(sd, sd) * a + alpha * np.eye(ci.size)
                    rhs = (Xy[ci] / a - mu * ym) / sd * a
                    w = np.linalg.solve(C, rhs) / sd
                    P[tgt][name].append(ym + Xte[:, ci] @ w - mu @ w)
        for tgt in TARGET_LIST:
            if not Yo[tgt]:
                continue
            yy = np.concatenate(Yo[tgt])
            PP = {k: np.concatenate(v) for k, v in P[tgt].items()}
            if tgt == "sign":
                PP = {k: np.clip(v, 0.01, 0.99) for k, v in PP.items()}
            preds_store.append({"h": h, "tgt": tgt, "y": yy, "P": PP, "fold": np.concatenate(Fo[tgt])})
    # metrics + tests
    rows = []
    for st in preds_store:
        h, tgt, yy, PP = st["h"], st["tgt"], st["y"], st["P"]
        sse0 = np.sum((yy - PP["B0"]) ** 2)
        base = {"asset": sym, "timeframe": tf, "mode": mode, "horizon": h, "target": tgt, "n_oos": int(yy.size)}
        perf = {}
        for k, v in PP.items():
            sse = np.sum((yy - v) ** 2)
            d = {"r2_oos_vs_B0": 1 - sse / sse0}
            if tgt == "ret":
                d["r2_oos_vs_zero"] = 1 - sse / np.sum(yy ** 2)
                d["hit_rate"] = float(np.mean(np.sign(v - 0) == np.sign(yy)))
            if tgt == "sign":
                d["brier"] = float(np.mean((yy - v) ** 2))
                d["logloss"] = float(-np.mean(yy * np.log(v) + (1 - yy) * np.log(1 - v)))
                d["auc"] = auc(yy.astype(int), v)
                d["accuracy"] = float(np.mean((v > 0.5) == (yy > 0.5)))
            perf[k] = d
        for comp, r_, u_ in comps:
            t, p = clark_west(yy, PP[r_], PP[u_], h)
            row = base | {"comparison": f"{u_} vs {r_}", "unrestricted": u_, "restricted": r_,
                          "indicator": u_.split("+")[-1].replace("IND_", "") if ("IND_" in u_ or "+" in u_) else u_,
                          "cw_t": t, "p_value": p,
                          "r2_unrestricted": perf[u_]["r2_oos_vs_B0"], "r2_restricted": perf[r_]["r2_oos_vs_B0"],
                          "delta_r2": perf[u_]["r2_oos_vs_B0"] - perf[r_]["r2_oos_vs_B0"]}
            row["delta_r2_ci_lo"], row["delta_r2_ci_hi"] = delta_r2_ci(yy, PP[r_], PP[u_], PP["B0"], h)
            if tgt == "sign":
                row |= {"auc_unrestricted": perf[u_]["auc"], "auc_restricted": perf[r_]["auc"],
                        "delta_logloss": perf[r_]["logloss"] - perf[u_]["logloss"]}
            if tgt == "ret":
                row |= {"r2_vs_zero_unrestricted": perf[u_]["r2_oos_vs_zero"],
                        "hit_rate_unrestricted": perf[u_]["hit_rate"]}
            # robustness across market phases: Delta R2 within each test fold (year)
            fl = st["fold"]
            parts_, npos = [], 0
            for fn in dict.fromkeys(fl):
                m_ = fl == fn
                s0 = np.sum((yy[m_] - PP["B0"][m_]) ** 2)
                dr = (np.sum((yy[m_] - PP[r_][m_]) ** 2) - np.sum((yy[m_] - PP[u_][m_]) ** 2)) / s0 if s0 > 0 else np.nan
                parts_.append(f"{fn}:{dr * 1e4:+.2f}")
                npos += int(dr > 0)
            row["delta_r2_bp_by_fold"] = ";".join(parts_)
            row["n_folds_positive"] = npos
            row["n_folds"] = len(parts_)
            rows.append(row)
    return pd.DataFrame(rows), pd.DataFrame(fold_rows)
