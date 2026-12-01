"""Matplotlib figures, each rendered twice (light and dark theme) for the HTML report.

Colour roles: the REAL series is always drawn in the text ink; null models use a fixed,
validated categorical order (dataviz reference palette, light and dark steps).
"""
from __future__ import annotations

import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

THEMES = {
    "light": {"bg": "#ffffff", "ink": "#191919", "ink2": "#666666", "grid": "#e6e6e6",
              "cat": ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"],
              "seq": "Blues", "accent": "#0d7680", "neg": "#990f3d"},
    "dark": {"bg": "#191919", "ink": "#efefef", "ink2": "#9c9c9c", "grid": "#333333",
             "cat": ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"],
             "seq": "Blues_r", "accent": "#3fb3bd", "neg": "#e0577f"},
}
MODEL_ORDER = ["M0", "M1", "M2_L100", "M3", "M4", "M5", "M2_L10", "M2_L500"]


def model_color(th, m):
    return th["cat"][MODEL_ORDER.index(m)] if m in MODEL_ORDER else th["ink2"]


def _apply(th):
    plt.rcParams.update({
        "figure.facecolor": th["bg"], "axes.facecolor": th["bg"], "savefig.facecolor": th["bg"],
        "text.color": th["ink"], "axes.labelcolor": th["ink"], "axes.edgecolor": th["ink2"],
        "xtick.color": th["ink2"], "ytick.color": th["ink2"], "axes.grid": True, "grid.color": th["grid"],
        "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10.5,
        "axes.titlesize": 11, "axes.titleweight": "bold", "legend.frameon": False, "lines.linewidth": 2.0,
        "font.family": "DejaVu Sans",
    })


def render(fn, name: str, outdir: Path, *args, **kw) -> dict[str, str]:
    """Run a figure function under both themes; returns {theme: png_path}."""
    outdir.mkdir(parents=True, exist_ok=True)
    out = {}
    for tname, th in THEMES.items():
        _apply(th)
        fig = fn(th, *args, **kw)
        if fig is None:
            return {}
        p = outdir / f"{name}_{tname}.png"
        fig.savefig(p, dpi=110, bbox_inches="tight")
        plt.close(fig)
        out[tname] = str(p)
    return out


# ----------------------------------------------------------------------------- figures
def fig_data_overview(th, prices: dict, bounds: dict):
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for i, (sym, s) in enumerate(prices.items()):
        ax.plot(s.index, np.log10(s.values), color=th["cat"][i], lw=1.4, label=sym)
        ax.annotate(sym.replace("USDT", ""), (s.index[-1], np.log10(s.values[-1])), xytext=(4, 0),
                    textcoords="offset points", color=th["ink"], fontsize=9, va="center")
    for (lo, hi), lab in ((bounds["valid"], "Validierung"), (bounds["holdout"], "Holdout")):
        ax.axvspan(lo, hi, color=th["ink2"], alpha=0.10 if lab == "Validierung" else 0.20, lw=0)
        ax.text(lo, ax.get_ylim()[1], " " + lab, va="top", color=th["ink2"], fontsize=9)
    ax.set_ylabel("log10 Schlusskurs (USDT)")
    ax.legend(loc="upper left", ncol=3)
    ax.set_title("Datenbasis: Tageskerzen und chronologische Aufteilung")
    return fig


def fig_surrogate_validation(th, share, props, models):
    fig, ax = plt.subplots(figsize=(8.8, 0.33 * len(props) + 1.4))
    im = ax.imshow(share, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(models)), models)
    ax.set_yticks(range(len(props)), props)
    ax.grid(False)
    for i in range(share.shape[0]):
        for j in range(share.shape[1]):
            v = share[i, j]
            ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8,
                    color="#ffffff" if v > 0.55 else "#191919")
    ax.set_title("Anteil der 15 Serien, in denen die Eigenschaft im zentralen 95%-Band der Surrogate liegt")
    fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    return fig


def fig_real_vs_null_hist(th, real_h: dict, null_h: dict, specs: dict, title: str):
    keys = list(real_h)
    fig, axes = plt.subplots(1, len(keys), figsize=(3.1 * len(keys), 3.1))
    for ax, k in zip(np.atleast_1d(axes), keys):
        lo, hi = specs[k]
        x = np.linspace(lo, hi, real_h[k].size + 1)
        xc = 0.5 * (x[1:] + x[:-1])
        w = x[1] - x[0]
        for m, h in null_h[k].items():
            ax.plot(xc, h / h.sum() / w, color=model_color(th, m), lw=1.4, label=m)
        ax.plot(xc, real_h[k] / real_h[k].sum() / w, color=th["ink"], lw=2.2, label="real")
        ax.set_title(k)
        ax.set_yticks([])
    h_, l_ = np.atleast_1d(axes)[0].get_legend_handles_labels()
    fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.legend(h_, l_, loc="lower center", ncol=len(l_), fontsize=9)
    return fig


def fig_mc_null(th, panels: list[dict], title: str):
    n = len(panels)
    cols = 3
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(10.5, 2.8 * rows))
    axes = np.atleast_1d(axes).ravel()
    for ax, pnl in zip(axes, panels):
        allv = np.concatenate([v[np.isfinite(v)] for v in pnl["null"].values()] + [[pnl["real"]]])
        lo, hi = np.quantile(allv, [0.001, 0.999])
        lo, hi = min(lo, pnl["real"]), max(hi, pnl["real"])
        bins = np.linspace(lo, hi, 60)
        for m, v in pnl["null"].items():
            ax.hist(v[np.isfinite(v)], bins=bins, histtype="step", lw=1.5, color=model_color(th, m), label=m,
                    density=True)
        ax.axvline(pnl["real"], color=th["ink"], lw=2.2)
        ax.text(pnl["real"], ax.get_ylim()[1] * 0.95, " real", color=th["ink"], fontsize=8.5, va="top")
        ax.set_title(pnl["name"], fontsize=9.5)
        ax.set_yticks([])
    for ax in axes[n:]:
        ax.set_visible(False)
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.legend(h_, l_, loc="lower center", ncol=len(l_), fontsize=9)
    return fig


def fig_illusion(th, panels: list[dict], title: str):
    """panels: [{label, o,h,l,c, ind}] - price + EMA20/50/200 + Bollinger; RSI; ADX."""
    n = len(panels)
    fig, axes = plt.subplots(3, n, figsize=(3.2 * n, 6.4), gridspec_kw={"height_ratios": [3, 1, 1]}, sharex="col")
    for j, p in enumerate(panels):
        ax, ar, aa = axes[0, j], axes[1, j], axes[2, j]
        x = np.arange(p["c"].size)
        up = p["c"] >= p["o"]
        ax.vlines(x, p["l"], p["h"], color=th["ink2"], lw=0.6)
        ax.vlines(x[up], p["o"][up], p["c"][up], color=th["accent"], lw=2.0)
        ax.vlines(x[~up], p["c"][~up], p["o"][~up], color=th["neg"], lw=2.0)
        ind = p["ind"]
        ax.plot(x, ind["ema20"], color=th["cat"][0], lw=1.1)
        ax.plot(x, ind["ema50"], color=th["cat"][1], lw=1.1)
        ax.plot(x, ind["ema200"], color=th["cat"][6], lw=1.1)
        ax.fill_between(x, ind["bb_lo"], ind["bb_up"], color=th["ink2"], alpha=0.12, lw=0)
        ax.set_title(p["label"], fontsize=12)
        ax.set_yticks([])
        ar.plot(x, ind["rsi"], color=th["ink"], lw=1.0)
        ar.axhspan(70, 100, color=th["neg"], alpha=0.12, lw=0)
        ar.axhspan(0, 30, color=th["accent"], alpha=0.12, lw=0)
        ar.set_ylim(0, 100)
        aa.plot(x, ind["adx"], color=th["ink"], lw=1.0)
        aa.axhline(25, color=th["neg"], lw=0.8, ls="--")
        aa.set_ylim(0, 70)
        if j == 0:
            ar.set_ylabel("RSI")
            aa.set_ylabel("ADX")
        else:
            ar.set_yticklabels([])
            aa.set_yticklabels([])
        aa.set_xticks([])
    fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout()
    return fig


def fig_heatmap(th, mat, rows, cols, title, fmt="{:.0%}", vmax=1.0, cbar=True):
    fig, ax = plt.subplots(figsize=(1.0 * len(cols) + 2.8, 0.36 * len(rows) + 1.3))
    im = ax.imshow(mat, cmap="Blues", vmin=0, vmax=vmax, aspect="auto")
    ax.set_xticks(range(len(cols)), cols, rotation=0)
    ax.set_yticks(range(len(rows)), rows)
    ax.grid(False)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat[i, j]
            if np.isfinite(v):
                ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=8,
                        color="#ffffff" if v > 0.55 * vmax else "#191919")
    ax.set_title(title)
    if cbar:
        fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    return fig


def fig_mi_horizons(th, data: dict, title: str):
    """data[target][family] = (horizons, values)."""
    targets = list(data)
    fig, axes = plt.subplots(1, len(targets), figsize=(3.6 * len(targets), 3.3), sharey=False)
    fams = ["EMA", "RSI", "MACD", "BB", "ADX", "BENCH"]
    for ax, t in zip(np.atleast_1d(axes), targets):
        for i, f in enumerate(fams):
            if f in data[t]:
                hs, v = data[t][f]
                col = th["ink"] if f == "BENCH" else th["cat"][i]
                ax.plot(hs, np.asarray(v) * 1000, marker="o", ms=4, color=col, lw=2.2 if f == "BENCH" else 1.5,
                        ls="--" if f == "BENCH" else "-", label="Benchmark" if f == "BENCH" else f)
        ax.set_xscale("log")
        ax.set_xticks([1, 3, 5, 10, 20], ["1", "3", "5", "10", "20"])
        ax.set_title(t)
        ax.set_xlabel("Horizont (Kerzen)")
    np.atleast_1d(axes)[0].set_ylabel("bias-korrigierte MI (millibit)")
    h_, l_ = np.atleast_1d(axes)[0].get_legend_handles_labels()
    fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.legend(h_, l_, loc="lower center", ncol=6, fontsize=9)
    return fig


def fig_oos(th, df, title: str):
    """Strip plot of Delta R2_OS (BENCH+family vs BENCH) per family and target; filled = significant."""
    targets = [t for t in ("ret", "sign", "absret", "rv") if t in set(df["target"])]
    fams = ["EMA", "RSI", "MACD", "BB", "ADX", "ALL"]
    fig, axes = plt.subplots(1, len(targets), figsize=(3.3 * len(targets), 3.4), sharey=True)
    rng = np.random.default_rng(0)
    for ax, t in zip(np.atleast_1d(axes), targets):
        d = df[df["target"] == t]
        for i, f in enumerate(fams):
            g = d[d["indicator"] == f]
            y = i + rng.uniform(-0.25, 0.25, len(g))
            v = g["delta_r2"].to_numpy() * 1e4
            sig = g["useful"].to_numpy(bool)
            ax.scatter(v[~sig], y[~sig], s=10, facecolors="none", edgecolors=th["ink2"], lw=0.7)
            ax.scatter(v[sig], y[sig], s=16, color=th["accent"])
        ax.axvline(0, color=th["ink"], lw=1)
        ax.set_yticks(range(len(fams)), fams)
        ax.set_title(t)
        ax.set_xlabel("ΔR²_OS (Basispunkte, symlog)")
        ax.set_xscale("symlog", linthresh=10)
        lim = np.nanmax(np.abs(d["delta_r2"].to_numpy() * 1e4)) if len(d) else 10
        ax.set_xlim(-lim * 1.3, lim * 1.3)
    fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout()
    return fig


def fig_rolling_z(th, t, series: dict, title: str):
    n = len(series)
    fig, axes = plt.subplots(n, 1, figsize=(10, 1.6 * n + 0.6), sharex=True)
    for ax, (name, z) in zip(np.atleast_1d(axes), series.items()):
        ax.axhspan(-1.96, 1.96, color=th["ink2"], alpha=0.12, lw=0)
        ax.plot(t, z, color=th["accent"], lw=0.9)
        out = np.abs(z) > 1.96
        ax.scatter(np.asarray(t)[out], np.asarray(z)[out], s=4, color=th["neg"], zorder=3)
        ax.set_ylabel(name, rotation=0, ha="right", va="center")
        ax.set_ylim(-5, 5)
    fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout()
    return fig


def fig_econ(th, df, title: str):
    """Net Sharpe (base costs) per rule and timeframe, with the null-model 95% quantile and buy & hold."""
    tfs = [t for t in ["5m", "15m", "1h", "4h", "1d"] if t in set(df["timeframe"])]
    rules = ["EMA_TREND", "EMA_CROSS", "MACD", "ADX_TREND", "RSI_MR", "BB_MR", "BB_BREAKOUT"]
    fig, axes = plt.subplots(1, len(tfs), figsize=(2.6 * len(tfs) + 1.5, 3.6), sharey=True)
    assets = sorted(set(df["asset"]))
    for ax, tf in zip(np.atleast_1d(axes), tfs):
        d = df[df["timeframe"] == tf]
        for i, r in enumerate(rules):
            for k, a in enumerate(assets):
                g = d[(d["rule"] == r) & (d["asset"] == a)]
                if not len(g):
                    continue
                ax.scatter(g["sharpe_net_base"], [i + (k - 1) * 0.2], s=18, color=th["cat"][k],
                           label=a.replace("USDT", "") if (i == 0 and tf == tfs[0]) else None)
        for k, a in enumerate(assets):
            bh = d[(d["rule"] == "BUY_HOLD") & (d["asset"] == a)]["sharpe_gross"]
            if len(bh):
                ax.axvline(float(bh.iloc[0]), color=th["cat"][k], lw=0.8, ls=":")
        ax.axvline(0, color=th["ink"], lw=1)
        ax.set_yticks(range(len(rules)), rules)
        ax.set_title(tf)
        ax.set_xlabel("Sharpe netto")
    np.atleast_1d(axes)[0].legend(fontsize=8, loc="lower left")
    fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout()
    return fig


def png_bytes(path: str) -> bytes:
    return Path(path).read_bytes()


def to_buf(fig) -> bytes:
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=110, bbox_inches="tight")
    return b.getvalue()
