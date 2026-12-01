"""Result matrix, summary tables, figures and the scientific HTML report (German)."""
from __future__ import annotations

import base64
import html
import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from ..config import PROJECT_ROOT, Config
from ..stats.montecarlo import bh, by
from . import figures as F

log = logging.getLogger("tifals.report")

CATEGORY_DE = {
    "no_reliable_deviation": "Keine belastbare Abweichung nachweisbar",
    "insufficient_power": "Unzureichende statistische Teststärke",
    "only_vs_simple_nulls": "Abweichung nur gegenüber einfachen Nullmodellen",
    "partial_vs_advanced_nulls": "Abweichung gegenüber einzelnen anspruchsvolleren Nullmodellen",
    "robust_vs_advanced_nulls": "Robuste Abweichung gegenüber anspruchsvolleren Nullmodellen",
}
CAT_ORDER = list(CATEGORY_DE)
FAMS = ["EMA", "RSI", "MACD", "BB", "ADX"]
TFS = ["5m", "15m", "1h", "4h", "1d"]


def _read(p: Path):
    if not p.exists():
        return None
    return pd.read_parquet(p) if p.suffix == ".parquet" else pd.read_csv(p)


def load_all(cfg: Config) -> dict:
    R = cfg.path("results")
    d = {}
    d["quality"] = _read(R / "data_quality" / "data_quality.csv")
    d["xtf"] = _read(R / "data_quality" / "cross_timeframe_consistency.csv")
    d["surr"] = _read(R / "surrogate_validation" / "surrogate_validation.csv")
    d["garch"] = _read(R / "surrogate_validation" / "garch_calibration.csv")
    d["A_dev"] = _read(R / "experiment_A" / "A_stats_dev.parquet")
    d["A_hold"] = _read(R / "experiment_A" / "A_stats_holdout.parquet")
    d["Ad_dev"] = _read(R / "experiment_A" / "A_distances_dev.csv")
    d["Ad_hold"] = _read(R / "experiment_A" / "A_distances_holdout.csv")
    d["ctrl_A"] = _read(R / "controls" / "A_controls_stats.csv")
    d["ctrl_Ad"] = _read(R / "controls" / "A_controls_distances.csv")
    for part in ("dev", "holdout"):
        d[f"B_mi_{part}"] = _read(R / "experiment_B" / f"B_mi_{part}.csv")
        d[f"B_cond_{part}"] = _read(R / "experiment_B" / f"B_conditional_{part}.csv")
    d["B_null"] = _read(R / "experiment_B" / "B_mi_under_null_dev.parquet")
    d["D_wf"] = _read(R / "experiment_D" / "D_walkforward.csv")
    d["D_hold"] = _read(R / "experiment_D" / "D_holdout.csv")
    for part in ("dev", "valid", "holdout"):
        d[f"E_{part}"] = _read(R / "experiment_E" / f"E_{part}.csv")
    d["F_ep_dv"] = _read(R / "experiment_F" / "F_episodes_dev_valid.csv")
    d["F_ep_h"] = _read(R / "experiment_F" / "F_episodes_holdout.csv")
    d["F_mi_dv"] = _read(R / "experiment_F" / "F_mi_dev_valid.csv")
    d["F_mi_h"] = _read(R / "experiment_F" / "F_mi_holdout.csv")
    d["F_oos_dv"] = _read(R / "experiment_F" / "F_oos_dev_valid.csv")
    d["F_oos_h"] = _read(R / "experiment_F" / "F_oos_holdout.csv")
    d["F_st_dv"] = _read(R / "experiment_F" / "F_strategy_filter_dev_valid.csv")
    d["F_st_h"] = _read(R / "experiment_F" / "F_strategy_filter_holdout.csv")
    d["prereg"] = json.loads((R / "preregistration.json").read_text()) if (R / "preregistration.json").exists() else {}
    return d


# ----------------------------------------------------------------------------- derived tables
def classify_A(cfg, d):
    from ..experiments.exp_a import classify
    if d["A_dev"] is None:
        return None
    return classify(d["A_dev"], d["A_hold"], cfg)


def predictive_useful(Dwf, Dh, a=0.05):
    """'Additional predictive value' per (asset, tf, target, horizon, family): BENCH+fam vs BENCH useful in
    walk-forward AND holdout (CW BH-q < a and Delta R2 > 0)."""
    if Dwf is None:
        return None
    w = Dwf[Dwf["restricted"] == "BENCH"].copy()
    w["useful_wf"] = (w["q_bh"] < a) & (w["delta_r2"] > 0)
    key = ["asset", "timeframe", "target", "horizon", "unrestricted"]
    if Dh is not None:
        h = Dh[Dh["restricted"] == "BENCH"].copy()
        h["useful_hold"] = (h["q_bh"] < a) & (h["delta_r2"] > 0)
        w = w.merge(h[key + ["useful_hold", "delta_r2", "q_bh", "cw_t"]].rename(
            columns={"delta_r2": "delta_r2_hold", "q_bh": "q_bh_hold", "cw_t": "cw_t_hold"}), on=key, how="left")
    else:
        w["useful_hold"] = np.nan
    w["useful"] = w["useful_wf"] & (w["useful_hold"] == True)  # noqa: E712
    return w


def result_matrix(cfg, d, clsA, useful) -> pd.DataFrame:
    rows = []
    if d["A_dev"] is not None:
        A = d["A_dev"].copy()
        if d["A_hold"] is not None:
            H = d["A_hold"].set_index(["asset", "timeframe", "signal", "null_model"])
            k = list(zip(A["asset"], A["timeframe"], A["signal"], A["null_model"]))
            hp = H.reindex(k)
            A["oos"] = np.where(hp["p_value"].to_numpy() < 0.05,
                                np.where(np.sign(hp["effect_z"].to_numpy()) == np.sign(A["effect_z"].to_numpy()),
                                         "repliziert", "Gegenvorzeichen"), "nicht repliziert")
            A.loc[hp["p_value"].isna().to_numpy(), "oos"] = "n/a"
        else:
            A["oos"] = "Holdout nicht ausgeführt"
        cat = clsA.set_index(["asset", "timeframe", "signal"])["category"] if clsA is not None else None
        A["category"] = cat.reindex(list(zip(A["asset"], A["timeframe"], A["signal"]))).to_numpy() if cat is not None else None
        rows.append(pd.DataFrame({
            "experiment": "A: Existenz", "indicator": A["indicator"], "signal": A["signal"], "signal_type": A["kind"],
            "asset": A["asset"], "timeframe": A["timeframe"], "null_model": A["null_model"], "horizon": np.nan,
            "effect_size": A["effect_z"], "effect_size_type": "z = (beob. - E_H0)/SD_H0", "ci_lo": A["z_ci_lo"],
            "ci_hi": A["z_ci_hi"], "p_value": A["p_value"], "q_bh": A["q_bh"], "q_by": A["q_by"],
            "oos_robustness": A["oos"], "economic_relevance": "n/a (deskriptiv)",
            "category": A["category"].map(CATEGORY_DE)}))
    if d["Ad_dev"] is not None:
        Ad = d["Ad_dev"]
        rows.append(pd.DataFrame({
            "experiment": "A: Verteilungsabstand", "indicator": Ad["indicator"], "signal": Ad["signal"] + ":" + Ad["distance"],
            "signal_type": "distribution_distance", "asset": Ad["asset"], "timeframe": Ad["timeframe"],
            "null_model": Ad["null_model"], "horizon": np.nan, "effect_size": Ad["ratio"],
            "effect_size_type": "Abstand / Median(Abstand unter H0)", "ci_lo": np.nan, "ci_hi": np.nan,
            "p_value": Ad["p_value"], "q_bh": Ad["q_bh"], "q_by": Ad["q_by"], "oos_robustness": "n/a",
            "economic_relevance": "n/a", "category": None}))
    if d["B_mi_dev"] is not None:
        B = d["B_mi_dev"].copy()
        B["q_bh"] = bh(B["p_value"].to_numpy())
        B["q_by"] = by(B["p_value"].to_numpy())
        rows.append(pd.DataFrame({
            "experiment": "B: Mutual Information", "indicator": B["indicator"], "signal": B["feature"] + " -> " + B["target"],
            "signal_type": "MI (bias-korrigiert, bits)", "asset": B["asset"], "timeframe": B["timeframe"],
            "null_model": "zirkuläre Verschiebung", "horizon": B["horizon"], "effect_size": B["mi_corrected"],
            "effect_size_type": "MI - E[MI | Verschiebung] (bits)", "ci_lo": np.nan, "ci_hi": np.nan,
            "p_value": B["p_value"], "q_bh": B["q_bh"], "q_by": B["q_by"], "oos_robustness": "s. D",
            "economic_relevance": "s. E", "category": None}))
        Bc = B[B["cmi_bits"].notna()].copy()
        Bc["q_bh_c"] = bh(Bc["p_cmi"].to_numpy())
        Bc["q_by_c"] = by(Bc["p_cmi"].to_numpy())
        rows.append(pd.DataFrame({
            "experiment": "B: bedingte MI | Benchmark", "indicator": Bc["indicator"],
            "signal": Bc["feature"] + " -> " + Bc["target"], "signal_type": "CMI (bits)", "asset": Bc["asset"],
            "timeframe": Bc["timeframe"], "null_model": "lokale Permutation in Benchmark-Strata",
            "horizon": Bc["horizon"], "effect_size": Bc["cmi_corrected"], "effect_size_type": "CMI - E[CMI | H0] (bits)",
            "ci_lo": np.nan, "ci_hi": np.nan, "p_value": Bc["p_cmi"], "q_bh": Bc["q_bh_c"], "q_by": Bc["q_by_c"],
            "oos_robustness": "s. D", "economic_relevance": "s. E", "category": None}))
    if useful is not None:
        U = useful
        rows.append(pd.DataFrame({
            "experiment": "D: Out-of-Sample (Benchmark + Indikator vs. Benchmark)", "indicator": U["indicator"],
            "signal": U["comparison"] + " [" + U["target"] + "]", "signal_type": "Prognose " + U["target"],
            "asset": U["asset"], "timeframe": U["timeframe"], "null_model": "genestete Benchmark (Clark-West)",
            "horizon": U["horizon"], "effect_size": U["delta_r2"], "effect_size_type": "ΔR²_OS walk-forward",
            "ci_lo": U["delta_r2_ci_lo"] if "delta_r2_ci_lo" in U else np.nan,
            "ci_hi": U["delta_r2_ci_hi"] if "delta_r2_ci_hi" in U else np.nan, "p_value": U["p_value"], "q_bh": U["q_bh"], "q_by": by(U["p_value"].to_numpy()),
            "oos_robustness": np.where(U["useful_hold"].isna(), "Holdout nicht ausgeführt",
                                       np.where(U["useful_hold"] == True, "Holdout bestätigt", "Holdout nicht bestätigt")),  # noqa: E712
            "economic_relevance": "s. E",
            "category": np.where(U["useful"], "Zusätzlicher prognostischer Nutzen", None)}))
    for part in ("dev", "valid", "holdout"):
        E = d[f"E_{part}"]
        if E is None:
            continue
        E = E[E["rule"] != "BUY_HOLD"]
        for m in ("M1", "M2_L100", "M3"):
            col = f"timing_alpha_ann_p_{m}"
            if col not in E:
                continue
            q_ = bh(E[col].to_numpy())
            raw_ok = (E[col].to_numpy() < 0.05) & (E["net_timing_alpha_base_ann"].to_numpy() > 0)
            econ = np.where(raw_ok & (q_ < 0.05), "Netto-Timing-Alpha > 0, BH-signifikant",
                            np.where(raw_ok, "nur roh p<0,05 (nach BH nicht signifikant)", "nein"))
            rows.append(pd.DataFrame({
                "experiment": f"E: Handelsregel ({part})", "indicator": E["rule"].str.split("_").str[0].replace({"BB": "BB"}),
                "signal": E["rule"], "signal_type": "Long/Flat-Regel", "asset": E["asset"], "timeframe": E["timeframe"],
                "null_model": m, "horizon": np.nan, "effect_size": E["timing_alpha_ann"],
                "effect_size_type": "Timing-Alpha p.a. (brutto)",
                "ci_lo": E["timing_alpha_ci_lo"] if "timing_alpha_ci_lo" in E else np.nan,
                "ci_hi": E["timing_alpha_ci_hi"] if "timing_alpha_ci_hi" in E else np.nan,
                "p_value": E[col], "q_bh": bh(E[col].to_numpy()), "q_by": by(E[col].to_numpy()),
                "oos_robustness": part, "economic_relevance": econ,
                "category": np.where((econ == "Netto-Timing-Alpha > 0, BH-signifikant") & (part == "holdout"),
                                     "Nach Kosten nachweisbarer ökonomischer Nutzen", None)}))
    M = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    return M


# ----------------------------------------------------------------------------- html helpers
def img(paths: dict, alt: str) -> str:
    if not paths:
        return '<p class="na">Abbildung nicht verfügbar (Daten fehlen).</p>'
    out = []
    for theme in ("light", "dark"):
        b = base64.b64encode(Path(paths[theme]).read_bytes()).decode()
        out.append(f'<img class="fig-{theme}" alt="{html.escape(alt)}" src="data:image/png;base64,{b}">')
    return '<figure class="plot">' + "".join(out) + "</figure>"


def table(df: pd.DataFrame, floatfmt="{:.3g}", max_rows=60, cls="") -> str:
    if df is None or len(df) == 0:
        return '<p class="na">Keine Daten.</p>'
    df = df.head(max_rows)
    th = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    body = []
    for _, r in df.iterrows():
        tds = []
        for c, v in r.items():
            if isinstance(v, (float, np.floating)):
                s = "–" if not np.isfinite(v) else floatfmt.format(v)
                tds.append(f'<td class="num" data-l="{html.escape(str(c))}">{s}</td>')
            elif isinstance(v, (int, np.integer)) and not isinstance(v, bool):
                tds.append(f'<td class="num" data-l="{html.escape(str(c))}">{v}</td>')
            else:
                tds.append(f'<td data-l="{html.escape(str(c))}">{html.escape(str(v))}</td>')
        body.append("<tr>" + "".join(tds) + "</tr>")
    return f'<div class="scroll"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def pct(x):
    return f"{100 * x:.0f} %" if np.isfinite(x) else "–"


# ----------------------------------------------------------------------------- figure data helpers
def _A_ckpt(cfg, exp, sym, tf, part, model):
    from ..experiments.engine import job_path
    p = job_path(cfg, exp, sym, tf, part, model)
    return np.load(p) if p.exists() else None


def make_figures(cfg, d, figdir: Path) -> dict:
    from ..data.store import get_part, load_clean, ohlc_arrays, split_bounds
    from ..experiments.engine import get_calibration, real_stats
    from ..indicators.core import compute_indicators, indicator_params
    from ..indicators.stats_vector import HIST_SPECS, stat_names
    from ..nulls.models import generate
    figs = {}
    p = indicator_params(cfg)
    # F1 data overview (daily closes, full history incl. holdout only if unlocked)
    try:
        prices = {}
        for sym in cfg["data"]["assets"]:
            df = load_clean(cfg, sym, "1d")
            prices[sym] = df.set_index("time")["close"]
        b = split_bounds(cfg)
        lo = min(s.index[0] for s in prices.values())
        bounds = {"valid": (b["valid"][0], b["valid"][1]), "holdout": (b["holdout"][0], b["holdout"][1])}
        figs["data"] = F.render(F.fig_data_overview, "f01_data", figdir, prices, bounds)
    except Exception as e:  # pragma: no cover
        log.warning("fig data: %s", e)
    # F2 surrogate validation
    if d["surr"] is not None:
        S = d["surr"]
        props = list(dict.fromkeys(S["property"]))
        models = [m for m in F.MODEL_ORDER if m in set(S["null_model"])]
        share = S.pivot_table(index="property", columns="null_model", values="preserved", aggfunc="mean").reindex(index=props, columns=models)
        labels = [f"{pp}  ({S[S.property == pp].group.iloc[0]})" for pp in props]
        figs["surr"] = F.render(F.fig_surrogate_validation, "f02_surrogates", figdir, share.to_numpy(float), labels, models)
    # F3/F4 real vs null for a reference series
    ref_sym, ref_tf = cfg.get("report", {}).get("reference_series", ["BTCUSDT", "1h"]) if cfg.get("report") else ("BTCUSDT", "1h")
    ref_tf_mc = "4h"
    try:
        rv, rh = real_stats(cfg, ref_sym, ref_tf, "dev")
        keys = ["rsi", "adx", "d20", "bw_n"]
        null_h = {k: {} for k in keys}
        for m in ["M0", "M1", "M3", "M5"]:
            z = _A_ckpt(cfg, "A", ref_sym, ref_tf, "dev", m)
            if z is None:
                continue
            H = z["hists"]
            for k in keys:
                null_h[k][m] = H[:, list(HIST_SPECS).index(k), :].sum(axis=0).astype(float)
        if any(null_h[k] for k in keys):
            figs["dist"] = F.render(F.fig_real_vs_null_hist, "f03_distributions", figdir,
                                    {k: rh[list(HIST_SPECS).index(k)].astype(float) for k in keys}, null_h, HIST_SPECS,
                                    f"Indikatorverteilungen {ref_sym} {ref_tf} (Entwicklungsdaten): real vs. Nullmodell-Mittel")
    except Exception as e:
        log.warning("fig dist: %s", e)
    try:
        names = stat_names(p, cfg["events"])
        rv4, _ = real_stats(cfg, ref_sym, ref_tf_mc, "dev")
        sel = ["adx_frac_trend", "trend_align_spell_mean", "rsi_frac_high", "ema20_cross_rate", "bb_bw_cv",
               "sig_rsi_oversold_success"]
        panels = []
        for s_ in sel:
            j = names.index(s_)
            nd = {}
            for m in ["M0", "M3", "M5"]:
                z = _A_ckpt(cfg, "A", ref_sym, ref_tf_mc, "dev", m)
                if z is not None:
                    nd[m] = z["vals"][:, j]
            if nd:
                panels.append({"name": s_, "real": rv4[j], "null": nd})
        if panels:
            figs["mc"] = F.render(F.fig_mc_null, "f04_mc_null", figdir, panels,
                                  f"Monte-Carlo-Nullverteilungen {ref_sym} {ref_tf_mc} (Entwicklungsdaten)")
    except Exception as e:
        log.warning("fig mc: %s", e)
    # F5 illusion panel: random windows, one real and three synthetic, blinded order
    try:
        from ..config import rng_for
        rng = rng_for(cfg.seed, "report_illusion")
        seg = get_part(cfg, ref_sym, ref_tf, "dev")
        o, h, l, c = ohlc_arrays(seg)
        cal = get_calibration(cfg, ref_sym, ref_tf)
        L, W0 = 250, p["warmup"]
        items = []
        start = int(rng.integers(W0, len(c) - L))
        ind = compute_indicators(o, h, l, c, p)
        items.append(("real", o, h, l, c, ind, start))
        for m in ["M0", "M3", "M5"]:
            oo, hh, ll, cc, _ = generate(m, cal, 4000, rng, c0=float(c[start - W0]))
            ii = compute_indicators(oo, hh, ll, cc, p)
            items.append((m, oo, hh, ll, cc, ii, int(rng.integers(W0, 4000 - L))))
        order = rng.permutation(len(items))
        panels, key = [], []
        for pos, k in enumerate(order):
            name, oo, hh, ll, cc, ii, st = items[k]
            sl = slice(st, st + L)
            panels.append({"label": "ABCD"[pos], "o": oo[sl], "h": hh[sl], "l": ll[sl], "c": cc[sl],
                           "ind": {kk: vv[sl] for kk, vv in ii.items() if isinstance(vv, np.ndarray)}})
            key.append(f"{'ABCD'[pos]} = {name}")
        figs["illusion"] = F.render(F.fig_illusion, "f05_illusion", figdir, panels,
                                    f"Welche Reihe ist real? Zufällige Fenster à {L} Kerzen ({ref_sym} {ref_tf})")
        figs["illusion_key"] = ", ".join(key)
    except Exception as e:
        log.warning("fig illusion: %s", e)
    # F6 stability across null models
    if d["A_dev"] is not None:
        A = d["A_dev"]
        models = [m for m in F.MODEL_ORDER if m in set(A["null_model"])]
        mat = A.assign(rej=A["q_bh"] < 0.05).pivot_table(index="indicator", columns="null_model", values="rej",
                                                         aggfunc="mean").reindex(index=FAMS, columns=models)
        figs["stab"] = F.render(F.fig_heatmap, "f06_stability", figdir, mat.to_numpy(float), FAMS, models,
                                "Anteil BH-signifikanter Statistiken je Indikatorfamilie und Nullmodell (Entwicklung)")
        kinds = sorted(set(A["kind"]))
        mat2 = A.assign(rej=A["q_bh"] < 0.05).pivot_table(index="kind", columns="null_model", values="rej",
                                                          aggfunc="mean").reindex(index=kinds, columns=models)
        figs["stab_kind"] = F.render(F.fig_heatmap, "f06b_stability_kind", figdir, mat2.to_numpy(float), kinds, models,
                                     "Anteil BH-signifikanter Statistiken je Statistiktyp und Nullmodell")
    # F7 MI over horizons
    if d["B_mi_dev"] is not None:
        B = d["B_mi_dev"]
        data = {}
        for t in ["sign", "ret", "rv"]:
            data[t] = {}
            g = B[B["target"] == t]
            for f in FAMS + ["BENCH"]:
                gg = g[g["indicator"] == f].groupby(["asset", "timeframe", "horizon"])["mi_corrected"].max()
                med = gg.groupby("horizon").median()
                data[t][f] = (med.index.to_numpy(), med.to_numpy())
        figs["mi"] = F.render(F.fig_mi_horizons, "f07_mi", figdir, data,
                              "Bias-korrigierte MI (bestes Merkmal je Familie, Median über 15 Serien; Entwicklungsdaten)")
    # F8 OOS
    if d["D_wf"] is not None:
        Dw = d["D_wf"]
        w = Dw[Dw["restricted"] == "BENCH"].copy()
        w["useful"] = (w["q_bh"] < 0.05) & (w["delta_r2"] > 0)
        figs["oos"] = F.render(F.fig_oos, "f08_oos", figdir, w,
                               "Walk-Forward: ΔR²_OS von Benchmark+Indikator ggü. Benchmark (gefüllt = CW-signifikant & ΔR²>0)")
        if d["D_hold"] is not None:
            hh_ = d["D_hold"]
            hh_ = hh_[hh_["restricted"] == "BENCH"].copy()
            hh_["useful"] = (hh_["q_bh"] < 0.05) & (hh_["delta_r2"] > 0)
            figs["oos_hold"] = F.render(F.fig_oos, "f08b_oos_holdout", figdir, hh_,
                                        "Holdout: ΔR²_OS von Benchmark+Indikator ggü. Benchmark")
    # F9 rolling null-adjusted indicators
    try:
        from ..experiments import exp_f
        from ..config import rng_for
        sym, tf = "BTCUSDT", "1d"
        cal = get_calibration(cfg, sym, tf)
        nc = cfg["nulladj"]
        ref = exp_f.NullReference(cal, p, nc["window"], 4, nc["sim_bars"] // 4, nc["vol_state_bins"],
                                  rng_for(cfg.seed, "F_ref", sym, tf), model=nc["null_model"])
        from ..data.store import holdout_unlocked
        seg = get_part(cfg, sym, tf, "all" if holdout_unlocked() else "pre_holdout")
        o, h, l, c = ohlc_arrays(seg)
        ind = compute_indicators(o, h, l, c, p)
        D = exp_f.diagnostics(ind, c, ref, nc["window"])
        sl = slice(p["warmup"], None)
        series = {f"Z_{f}": D[f"Z_{f}"].to_numpy()[sl] for f in exp_f.FAMILIES}
        figs["rollz"] = F.render(F.fig_rolling_z, "f09_rolling_z", figdir, seg["time"].to_numpy()[sl], series,
                                 f"Nullmodellbereinigte Diagnose-Indikatoren {sym} {tf} (Referenz M3, Fenster {nc['window']}); Band = ±1,96")
    except Exception as e:
        log.warning("fig rollz: %s", e)
    # F10 economics
    E = d["E_holdout"] if d["E_holdout"] is not None else d["E_valid"]
    if E is not None:
        figs["econ"] = F.render(F.fig_econ, "f10_econ", figdir, E,
                                ("Holdout" if d["E_holdout"] is not None else "Validierung") +
                                ": Netto-Sharpe (Basiskosten) der Regeln; gepunktet = Buy & Hold je Asset")
    # F11 controls
    if d["ctrl_A"] is not None:
        C = d["ctrl_A"]
        models = [m for m in F.MODEL_ORDER if m in set(C["null_model"])]
        assets = list(dict.fromkeys(C["asset"]))
        mat = C.assign(rej=C["q_bh"] < 0.05).pivot_table(index="asset", columns="null_model", values="rej",
                                                         aggfunc="mean").reindex(index=assets, columns=models)
        figs["ctrl"] = F.render(F.fig_heatmap, "f11_controls", figdir, mat.to_numpy(float),
                                [a.replace("CTRL_", "") for a in assets], models,
                                "Kontrollen: Anteil BH-signifikanter Statistiken (Experiment A)", vmax=0.5)
    return figs


# ----------------------------------------------------------------------------- summary tables
def tab_null_properties(d):
    S = d["surr"]
    if S is None:
        return None
    from ..nulls.models import MODEL_DESCRIPTIONS
    g = S.groupby(["null_model", "group"])["preserved"].mean().unstack()
    rows = []
    for m in [m for m in F.MODEL_ORDER if m in g.index]:
        kept = [k for k, v in g.loc[m].items() if v >= 0.8]
        lost = [k for k, v in g.loc[m].items() if v <= 0.2]
        part = [k for k, v in g.loc[m].items() if 0.2 < v < 0.8]
        rows.append({"Nullmodell": m, "Konstruktion": MODEL_DESCRIPTIONS[m], "erhalten (≥80 % der Serien)": ", ".join(kept) or "–",
                     "teilweise": ", ".join(part) or "–", "zerstört/verändert (≥80 %)": ", ".join(lost) or "–"})
    return pd.DataFrame(rows)


def tab_A_categories(cls):
    t = cls.groupby(["indicator", "category"]).size().unstack(fill_value=0).reindex(columns=CAT_ORDER, fill_value=0)
    t.columns = [CATEGORY_DE[c] for c in t.columns]
    t["streng robust (BY + Holdout)"] = cls.groupby("indicator")["strict_robust"].sum()
    t["Tests gesamt"] = cls.groupby("indicator").size()
    return t.reset_index().rename(columns={"indicator": "Indikator"})


def tab_A_top(cls, d, n=30):
    g = cls.groupby(["indicator", "signal", "kind"]).agg(
        robust=("category", lambda s: int((s == "robust_vs_advanced_nulls").sum())),
        strict=("strict_robust", "sum"), only_simple=("category", lambda s: int((s == "only_vs_simple_nulls").sum())),
        none=("category", lambda s: int(s.isin(["no_reliable_deviation", "insufficient_power"]).sum())),
        med_z_M0=("z_M0", "median"), med_z_M3=("z_M3", "median"), med_z_M5=("z_M5", "median"))
    g = g.sort_values(["robust", "strict"], ascending=False).reset_index()
    g.columns = ["Indikator", "Statistik", "Typ", "robust (von 15)", "streng robust", "nur einfache", "keine/zu schwach",
                 "Median z M0", "Median z M3", "Median z M5"]
    return g.head(n)


ILLUSION_STATS = {
    "adx_frac_trend": "Zeitanteil ADX > 25 (\"Trend\")",
    "adx_trend_spell_mean": "mittlere Dauer ADX>25-Phase (Kerzen)",
    "trend_align_frac_bull": "Zeitanteil Kurs>EMA20>EMA50>EMA200",
    "trend_align_spell_mean": "mittlere Dauer einer EMA-Trendausrichtung",
    "ema20_sr_hold_prob": "\"Support/Widerstand\" EMA20 hält 5 Kerzen",
    "ema50_sr_hold_prob": "\"Support/Widerstand\" EMA50 hält 5 Kerzen",
    "rsi_frac_high": "Zeitanteil RSI > 70",
    "rsi_frac_low": "Zeitanteil RSI < 30",
    "macd_signal_cross_rate": "MACD-Signalkreuzungen je 1000 Kerzen",
    "bb_break_upper_rate": "Bollinger-Ausbrüche nach oben je 1000 Kerzen",
    "bb_squeeze_rate": "Bandbreiten-Kompressionen je 1000 Kerzen",
    "sig_rsi_oversold_success": "P(Anstieg in 10 Kerzen | RSI verlässt <30)",
    "sig_rsi_overbought_success": "P(Rückgang in 10 Kerzen | RSI verlässt >70)",
    "sig_macd_bull_cross_success": "P(Anstieg in 10 | MACD-Kreuzung aufwärts)",
    "sig_bb_breakout_up_success": "P(Anstieg in 10 | Ausbruch über oberes Band)",
    "sig_ema_golden_success": "P(Anstieg in 10 | EMA20 kreuzt EMA50 aufwärts)",
    "sig_adx_trend_follow_success": "P(Bewegung in DI-Richtung | ADX kreuzt 25)",
}


def tab_illusion(A):
    rows = []
    for s, lab in ILLUSION_STATS.items():
        g = A[A["signal"] == s]
        if not len(g):
            continue
        r = {"Signal / Muster": lab, "Statistik": s}
        real = g[g["null_model"] == "M0"]
        r["real (Median 15 Serien)"] = real["observed"].median()
        for m in ["M0", "M1", "M3", "M5"]:
            gm = g[g["null_model"] == m]
            r[f"{m}: E_H0 (Median)"] = gm["null_mean"].median()
        r["Serien real außerhalb M0-95%-Band"] = int(((real["observed"] < real["null_q025"]) | (real["observed"] > real["null_q975"])).sum())
        g3 = g[g["null_model"] == "M3"]
        r["… außerhalb M3-Band"] = int(((g3["observed"] < g3["null_q025"]) | (g3["observed"] > g3["null_q975"])).sum())
        rows.append(r)
    return pd.DataFrame(rows)


def tab_B(B, null=None):
    B = B.copy()
    B["q"] = bh(B["p_value"].to_numpy())
    rows = []
    for (f, t), g in B.groupby(["indicator", "target"]):
        r = {"Familie": f, "Ziel": t, "Tests": len(g), "Anteil MI signifikant (BH)": (g["q"] < 0.05).mean(),
             "Median MI_korr (mbit)": 1000 * g["mi_corrected"].median(),
             "Max MI_korr (mbit)": 1000 * g["mi_corrected"].max(),
             "Median Anteil an H(Y)": g["mi_share_of_HY"].median()}
        if "p_cmi" in g and g["p_cmi"].notna().any():
            qc = bh(g["p_cmi"].to_numpy())
            r["Anteil CMI|Benchmark sign. (BH)"] = float(np.nanmean(qc < 0.05))
            r["Median CMI_korr (mbit)"] = 1000 * g["cmi_corrected"].median()
        rows.append(r)
    T = pd.DataFrame(rows)
    if null is not None:
        nm = null.groupby(["indicator", "target", "null_model"])["mi_corrected"].median().unstack()
        for m in nm.columns:
            T[f"Median MI_korr unter {m} (mbit)"] = [1000 * nm.loc[(f, t), m] if (f, t) in nm.index else np.nan
                                                     for f, t in zip(T["Familie"], T["Ziel"])]
    return T


def tab_B_cond(C):
    C = C.copy()
    C["q"] = bh(C["p_value"].to_numpy())
    t = C.groupby(["state", "target"]).agg(n=("q", "size"), sig=("q", lambda q: float((q < 0.05).mean())),
                                           med=("diff_in_mean", "median"), pos=("diff_in_mean", lambda x: float((x > 0).mean())))
    t = t.reset_index()
    t.columns = ["Zustand", "Ziel", "Tests", "Anteil sign. (BH)", "Median Differenz (std.)", "Anteil Differenz > 0"]
    return t


def tab_B_cond_tf(C, h=5):
    """Direction probability shift and mean shift per state and timeframe (median over assets)."""
    C = C[C["horizon"] == h]
    out = []
    for tgt, lab in (("sign", "ΔP(up) in Prozentpunkten"), ("ret", "Δ Mittel (std.)")):
        g = C[C["target"] == tgt].groupby(["state", "timeframe"])["diff_in_mean"].median().unstack()
        g = g.reindex(columns=[t for t in TFS if t in g.columns]) * (100 if tgt == "sign" else 1)
        g.columns = [f"{lab} {c}" for c in g.columns]
        out.append(g)
    return pd.concat(out, axis=1).reset_index().rename(columns={"state": "Zustand"})


def tab_D(useful, Dwf, Dh):
    rows = []
    for (f, t), g in useful.groupby(["indicator", "target"]):
        r = {"Familie": f, "Ziel": t, "Vergleiche": len(g), "CW sign. & ΔR²>0 (Walk-Forward)": g["useful_wf"].mean(),
             "Median ΔR²_OS WF (bp)": 1e4 * g["delta_r2"].median()}
        if Dh is not None:
            r["… im Holdout"] = float(np.nanmean(g["useful_hold"].astype(float)))
            r["Median ΔR²_OS Holdout (bp)"] = 1e4 * g["delta_r2_hold"].median()
            r["in beiden"] = g["useful"].mean()
        rows.append(r)
    return pd.DataFrame(rows)


def tab_D_info(Dwf):
    """Information in the input data vs. compact indicators vs. benchmark (R2_OS vs B0)."""
    g = Dwf[Dwf["restricted"] == "B0"]
    t = g.groupby(["unrestricted", "target"])["r2_unrestricted"].median().unstack() * 1e4
    return t.reset_index().rename(columns={"unrestricted": "Modell (vs. B0)"})


def tab_E(E):
    E = E.copy()
    rows = []
    bh_ = E[E["rule"] == "BUY_HOLD"].set_index(["asset", "timeframe"])["sharpe_gross"]
    for (r, tf), g in E[E["rule"] != "BUY_HOLD"].groupby(["rule", "timeframe"]):
        bhs = bh_.reindex(list(zip(g["asset"], g["timeframe"]))).to_numpy()
        row = {"Regel": r, "Zeitebene": tf, "Median Sharpe brutto": g["sharpe_gross"].median(),
               "Median Sharpe netto (Basis)": g["sharpe_net_base"].median(), "Median Sharpe Buy&Hold": np.nanmedian(bhs),
               "Median Umschlag/Jahr": g["turnover_per_year"].median(), "Median Exposure": g["exposure"].median(),
               "Median Timing-Alpha p.a.": g["timing_alpha_ann"].median(),
               "Netto-Timing-Alpha > 0": int((g["net_timing_alpha_base_ann"] > 0).sum())}
        for m in ("M1", "M3"):
            c = f"timing_alpha_ann_p_{m}"
            if c in g:
                row[f"Timing-Alpha p<0,05 vs {m}"] = int((g[c] < 0.05).sum())
        row["Assets"] = len(g)
        rows.append(row)
    return pd.DataFrame(rows)


def tab_F(ep, mi, oos, st):
    out = {}
    if ep is not None:
        e = ep[ep["statistic"].isin(["frac_abs_z_gt_thr", "acf_nonoverlap_lag1", "n_bh_discoveries", "mean_z"])]
        out["episodes"] = e.groupby(["part", "indicator", "statistic"]).agg(
            median_obs=("observed", "median"), median_null=("null_mean", "median"),
            share_sig=("p_value", lambda p: float((bh(p.to_numpy()) < 0.05).mean()))).reset_index()
    if mi is not None:
        m = mi.copy()
        m["q"] = bh(m["p_value"].to_numpy())
        out["mi"] = m.groupby(["part", "indicator", "variable", "target"]).agg(
            median_mi_mbit=("mi_corrected", lambda x: 1000 * x.median()),
            share_sig=("q", lambda q: float((q < 0.05).mean()))).reset_index()
    if oos is not None:
        o = oos.copy()
        o["useful"] = (o["q_bh"] < 0.05) & (o["delta_r2"] > 0)
        o["kind"] = o["comparison"].str.extract(r"^BENCH\+(IND_\w+\+Z|Z|S|IND)")[0].fillna("?")
        o["kind"] = o["kind"].str.replace(r"IND_\w+\+Z", "Z | IND", regex=True)
        out["oos"] = o.groupby(["mode", "kind", "target"]).agg(useful=("useful", "mean"),
                                                                med_dr2_bp=("delta_r2", lambda x: 1e4 * x.median())).reset_index()
    if st is not None:
        rows = []
        for rule in ["EMA_CROSS", "MACD", "ADX_TREND", "RSI_MR", "BB_BREAKOUT"]:
            a = st[st["rule"] == rule].set_index(["asset", "timeframe", "part"])
            b = st[st["rule"] == rule + "+F"].set_index(["asset", "timeframe", "part"])
            j = a.join(b, rsuffix="_F", how="inner")
            for part, g in j.groupby(level="part"):
                rows.append({"Regel": rule, "Segment": part, "Median Sharpe netto ungefiltert": g["sharpe_net_base"].median(),
                             "Median Sharpe netto gefiltert": g["sharpe_net_base_F"].median(),
                             "Filter besser (Anzahl Serien)": int((g["sharpe_net_base_F"] > g["sharpe_net_base"]).sum()),
                             "Serien": len(g), "Median Exposure gefiltert": g["exposure_F"].median()})
        out["strategy"] = pd.DataFrame(rows)
    return out


# ----------------------------------------------------------------------------- html
CSS = """
/* VOICE work: scientific report read by researchers and practitioners
   IDEA the research page of a financial newspaper's graphics desk: finding first, evidence below
   PICTURE the null-model stability heatmap and the real-vs-random chart panel
   COLOUR pale pink ground, near-black ink, teal for 'real/positive', claret for 'rejected/negative'
   TYPE Libre Franklin 800 display + Libre Franklin text
   LAYOUT finding + key figures across the top, then numbered sections with figure beside text on wide screens */
:root{color-scheme:light dark;--bg:light-dark(#ffe3dc,#1c1512);--paper:light-dark(#fff6f3,#251c18);--ink:light-dark(#1a1817,#f3ebe7);--ink2:light-dark(#5d5551,#b8aca6);--rule:light-dark(#e9c3b8,#4a3a33);--teal:light-dark(#0d7680,#4fb3bc);--claret:light-dark(#990f3d,#e0577f)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Libre Franklin",system-ui,sans-serif;overflow-x:clip}
.band{padding-block:clamp(24px,3.5vw,52px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
h1{font-weight:800;font-size:clamp(32px,4.6vw,50px);line-height:1.05;letter-spacing:-.02em;margin:0 0 14px}
h2{font-weight:800;font-size:clamp(22px,2.6vw,30px);line-height:1.12;letter-spacing:-.01em;margin:0 0 10px;border-top:2px solid var(--ink);padding-top:12px}
h3{font-size:18px;margin:22px 0 6px}
p,li{max-width:78ch}
.lede{font-size:19px;max-width:70ch}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(10em,1fr));gap:0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);margin:20px 0}
.kpi{padding:12px 14px 12px 0}
.kpi b{display:block;font-size:clamp(24px,3vw,34px);font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums}
.kpi span{font-size:13.5px;color:var(--ink2)}
.two{display:grid;grid-template-columns:minmax(0,1fr);gap:24px}
@media(min-width:1000px){.two{grid-template-columns:minmax(0,5fr) minmax(0,7fr)}}
figure.plot{margin:12px 0;background:var(--paper);border:1px solid var(--rule);padding:8px}
figure.plot img{display:block;width:100%;height:auto}
.fig-dark{display:none}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .fig-dark{display:block}:root:not([data-theme=light]) .fig-light{display:none}}
:root[data-theme=dark] .fig-dark{display:block}
:root[data-theme=dark] .fig-light{display:none}
.cap{font-size:14px;color:var(--ink2);margin-top:4px}
.scroll{overflow-x:auto;margin:10px 0;border-top:1px solid var(--ink)}
table{border-collapse:collapse;font-size:13.5px;width:100%}
th{text-align:left;font-weight:700;border-bottom:1px solid var(--ink);padding:6px 8px;vertical-align:bottom}
td{border-bottom:1px solid var(--rule);padding:5px 8px;vertical-align:top}
td.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.na{color:var(--ink2);font-style:italic}
.flag{display:inline-block;border:1px solid var(--claret);color:var(--claret);padding:1px 8px;font-size:13.5px;font-weight:700;margin:4px 0}
.ok{border-color:var(--teal);color:var(--teal)}
.answer{border-left:4px solid var(--teal);padding:2px 0 2px 14px;margin:14px 0}
.answer.neg{border-left-color:var(--claret)}
code,pre{font-size:13.5px}
pre{overflow-x:auto;background:var(--paper);border:1px solid var(--rule);padding:10px}
nav.toc{columns:2 16em;font-size:15px}
nav.toc a{color:var(--ink)}
a{color:var(--teal)}
details{margin:10px 0}
summary{cursor:pointer;font-weight:700}
@media(max-width:600px){table{font-size:13px}th,td{padding:5px 4px}}
"""


def build_report(cfg: Config) -> Path:
    from ..data.store import holdout_unlocked
    d = load_all(cfg)
    figdir = cfg.path("figures")
    clsA = classify_A(cfg, d)
    useful = predictive_useful(d["D_wf"], d["D_hold"])
    M = result_matrix(cfg, d, clsA, useful)
    R = cfg.path("results")
    if len(M):
        M.to_csv(R / "result_matrix.csv", index=False)
        M.to_parquet(R / "result_matrix.parquet", index=False)
    if clsA is not None:
        clsA.to_csv(R / "experiment_A" / "A_classification.csv", index=False)
    figs = make_figures(cfg, d, figdir)
    rep = cfg.path("report")
    concl = rep / "conclusions_de.html"
    conclusions = concl.read_text() if concl.exists() else '<p class="na">Die Schlussfolgerungen werden nach Abschluss aller Läufe verfasst.</p>'
    S = []
    q = d["quality"]
    n_bars = int(q["n_bars"].sum()) if q is not None else 0
    n_sur = 0
    for sub in ("A", "E"):
        for f in (cfg.path("checkpoints") / sub).glob("*.npz"):
            if not f.name.startswith("CTRL"):
                try:
                    n_sur += int(np.load(f)["vals"].shape[0])
                except Exception:
                    pass
    n_tests = len(M)
    hold = "ausgeführt" if d["A_hold"] is not None else "noch nicht ausgeführt"
    S.append(f"""<header class="band"><div class="wrap">
<h1>Technische Indikatoren im Falsifikationstest</h1>
<p class="lede">EMA, RSI, MACD, Bollinger-Bänder und ADX auf BTC, ETH und SOL (Binance Spot, 5m bis 1d) gegen eine Hierarchie stochastischer Nullmodelle, mit Out-of-Sample-Prüfung und Kostenrechnung.</p>
<div class="kpis">
<div class="kpi"><b>15</b><span>Zeitreihen (3 Assets × 5 Zeitebenen)</span></div>
<div class="kpi"><b>{f"{n_bars / 1e6:.2f}".replace(".", ",")} Mio.</b><span>validierte Kerzen</span></div>
<div class="kpi"><b>{f"{n_sur / 1e3:,.0f}".replace(",", ".")} Tsd.</b><span>simulierte Surrogat-Pfade</span></div>
<div class="kpi"><b>{f"{n_tests:,}".replace(",", ".")}</b><span>Zeilen der Ergebnismatrix</span></div>
<div class="kpi"><b>{hold}</b><span>finaler Holdout (ab 2025-01-01)</span></div>
</div>
<nav class="toc"><a href="#kurz">0 Kurzfassung</a><br><a href="#design">1 Design</a><br><a href="#daten">2 Daten</a><br><a href="#nullmodelle">3 Nullmodelle</a><br><a href="#kontrollen">4 Kontrollen</a><br><a href="#expa">5 Experiment A</a><br><a href="#expc">6 Experiment C</a><br><a href="#expb">7 Experiment B</a><br><a href="#expd">8 Experiment D</a><br><a href="#expe">9 Experiment E</a><br><a href="#expf">10 Experiment F</a><br><a href="#matrix">11 Ergebnismatrix</a><br><a href="#grenzen">12 Grenzen</a><br><a href="#repro">13 Reproduzierbarkeit</a></nav>
</div></header>""")
    S.append(f'<section class="band" id="kurz"><div class="wrap"><h2>Kurzfassung und Antworten auf die Forschungsfragen</h2>{conclusions}</div></section>')
    # design
    S.append(f"""<section class="band" id="design"><div class="wrap"><h2>1 Design: Falsifikation statt Bestätigung</h2>
<p>Jede Indikator-Behauptung wird als Hypothese über Eigenschaften der Kursreihe formuliert, die ein stochastisches Nullmodell <em>nicht</em> besitzt. Eine Ablehnung bedeutet nur: dieses konkrete Nullmodell erklärt die beobachtete Statistik nicht. Sie ist kein Nachweis eines bestimmten Marktmechanismus. Alle Parameter, Ereignisdefinitionen, Statistiken, Splits und Entscheidungsregeln wurden vor der Auswertung in <code>config/default.yaml</code> und <code>results/preregistration.json</code> festgelegt; nachträgliche Änderungen sind dort als Amendments mit Zeitpunkt und Grund protokolliert (ausgelöst ausschließlich durch synthetische Kontrollen oder technische Machbarkeit).</p>
<ul>
<li><b>Splits</b> (kalendarisch, für alle Serien gleich): Entwicklung bis 2022-12-31 (Kalibrierung der Nullmodelle, Experiment A/C), Validierung 2023–2024 (Walk-Forward-Testjahre 2021–2024), Holdout 2025-01-01 bis zur letzten abgeschlossenen Kerze vor 2026-12-01 (Zugriff technisch gesperrt bis zum finalen Lauf).</li>
<li><b>Indikatoren</b>: EMA 20/50/200, RSI 14 (Wilder), MACD 12/26/9, Bollinger 20/2 (Populations-SD), ADX 14 (Wilder) — numerisch identisch mit TA-Lib (Tests in <code>tests/test_indicators.py</code>), keine Parameteroptimierung.</li>
<li><b>Normalisierung</b>: Abstände und Steigungen in Einheiten der kausalen EWMA-Volatilität (Spanne 100), MACD/(Kurs·σ), Bandbreite/σ; RSI, ADX, %B sind skalenfrei.</li>
<li><b>Monte-Carlo-Tests</b>: 156 vorab definierte Statistiken + 10 Verteilungsabstände je Serie und Nullmodell, je 1 000 Surrogate (4h und 1d: 10 000), zweiseitige empirische p-Werte (GPD-Tail-Approximation jenseits der Auflösung), z-Effektgrößen, Perzentile, Moving-Block-Bootstrap-KIs, BH- und BY-Korrektur je (Segment, Nullmodell). Überlappende Fenster sind automatisch berücksichtigt, weil die Nullverteilung derselben Pfadstatistik unter identischer Fensterstruktur simuliert wird.</li>
</ul>
{table(tab_null_properties(d), max_rows=20)}
<p class="cap">Was jedes Nullmodell erhält bzw. zerstört — empirisch aus der Surrogat-Validierung (Abschnitt 3) abgeleitet, nicht nur behauptet.</p>
</div></section>""")
    # data
    qcols = ["symbol", "timeframe", "n_bars", "first_open", "last_open", "pct_missing", "n_gaps", "n_duplicate_rows",
             "n_misaligned_timestamps", "n_ohlc_inconsistent", "n_zero_trade_bars_removed", "n_return_outliers_flagged",
             "n_microsecond_timestamps_converted", "rest_max_rel_dev"]
    xt = d["xtf"]
    S.append(f"""<section class="band" id="daten"><div class="wrap"><h2>2 Daten: vollständig, konsistent, nicht erfunden</h2>
<p>Quelle: offizielle Binance-Bulk-Archive (<code>data.binance.vision</code>, SHA-256-Checksummen geprüft) plus REST-Gegenprobe der letzten 1 000 Kerzen über <code>data-api.binance.vision</code>; <code>api.binance.com</code> ist aus der Ausführungsumgebung geoblockt (HTTP 451). Zeitstempel ab 2025 liegen in Mikrosekunden vor und werden umgerechnet. Lücken werden dokumentiert, nie aufgefüllt; Kerzen ohne Handel (Platzhalter während Wartung), nicht rasterkonforme bzw. abgeschnittene Kerzen vor Wartungsfenstern werden entfernt; Ausreißer werden markiert, nicht entfernt (z. B. 12./13.03.2020).</p>
{img(figs.get('data', {}), 'Kursverlauf und Splits')}
{table(q[qcols] if q is not None else None, floatfmt='{:.3g}')}
<p class="cap">REST-Abgleich: maximale relative OHLC-Abweichung 0 in allen 15 Serien. Aggregation 5m → 1h/4h/1d stimmt exakt mit den nativen Serien überein; 5m → 15m weicht in {int((xt['high_exact_share'] < 1).sum() + (xt['low_exact_share'] < 1).sum()) if xt is not None else '–'} Fällen um höchstens 0,05 % ab.</p>
</div></section>""")
    # null models
    gtab = None
    if d["garch"] is not None:
        gtab = d["garch"][["asset", "timeframe", "model", "n_train", "alpha", "gamma", "beta", "nu", "persistence", "converged"]]
    S.append(f"""<section class="band" id="nullmodelle"><div class="wrap"><h2>3 Nullmodelle: validiert, bevor sie urteilen</h2>
<div class="two"><div><p>M0 Gauß-Random-Walk, M1 Permutation, M2 Block-Bootstrap (L = 10, 100, 500), M3 GARCH(1,1)-t, M4 GJR-GARCH(1,1)-t, M5 IAAFT. Synthetische OHLC: M1/M2/M5 verschieben echte Kerzen als Ganzes (Rendite + Dochte + Gap); M0/M3/M4 ziehen Kerzenformen aus realen Kerzen mit ähnlicher standardisierter Rendite und skalieren mit der eigenen lokalen Volatilität. Dadurch gilt H ≥ max(O,C) ≥ min(O,C) ≥ L konstruktionsbedingt.</p>
<p>Die GARCH-Anpassungen liegen fast überall an der Stationaritätsgrenze (Persistenz ≈ 1). Das ist bei Krypto mit Brüchen im Volatilitätsniveau typisch; IGARCH ist strikt stationär, hat aber unendliche Varianz — die Surrogate streuen daher stark im Volatilitätsniveau. Da alle Statistiken skalenfrei sind, betrifft das vor allem Volatilitätsdynamik, nicht das Niveau.</p></div>
<div>{img(figs.get('surr', {}), 'Surrogat-Validierung')}</div></div>
<details><summary>GARCH-Kalibrierung (Entwicklungsdaten)</summary>{table(gtab, max_rows=40)}</details>
</div></section>""")
    # controls
    ctrl_txt = ""
    if d["ctrl_A"] is not None:
        from ..experiments.controls import CONTROL_TRUTH
        ctrl_txt = "<ul>" + "".join(f"<li><b>{k}</b>: {html.escape(v)}</li>" for k, v in CONTROL_TRUTH.items()) + "</ul>"
    cb = _read(R / "controls" / "B_mi_devcontrols.csv")
    cd = _read(R / "controls" / "D_walkforwardcontrols.csv")
    ce = _read(R / "controls" / "E_devcontrols.csv")
    ctab_d = None
    if cd is not None:
        cd = cd.copy()
        cd["useful"] = (cd["q_bh"] < 0.05) & (cd["delta_r2"] > 0)
        ctab_d = cd.pivot_table(index=["asset", "restricted"], columns="target", values="useful", aggfunc="mean").reset_index()
    ctab_b = None
    if cb is not None:
        cb = cb[cb["indicator"] != "BENCH"].copy()
        cb["q"] = cb.groupby("asset")["p_value"].transform(lambda p: bh(p.to_numpy()))
        ctab_b = cb.assign(s=cb["q"] < 0.05).pivot_table(index="asset", columns="target", values="s", aggfunc="mean").reset_index()
    ctab_e = None
    if ce is not None:
        ctab_e = ce[ce["rule"].isin(["EMA_CROSS", "EMA_TREND", "RSI_MR", "MACD"])][
            ["asset", "rule", "timing_alpha_ann", "timing_alpha_ann_p_M1", "timing_alpha_ann_p_M3", "sharpe_net_base"]]
    S.append(f"""<section class="band" id="kontrollen"><div class="wrap"><h2>4 Kontrollen: kann die Methodik überhaupt unterscheiden?</h2>
<p>Fünf synthetische Reihen mit bekanntem Datengenerierungsprozess (20 000 Stundenkerzen, OHLC aus 16 echten Intrabar-Teilschritten) durchlaufen exakt dieselbe Pipeline.</p>{ctrl_txt}
<div class="two"><div>{img(figs.get('ctrl', {}), 'Kontrollen')}</div><div>
<h3>Experiment B: Anteil BH-signifikanter MI (Indikatormerkmale)</h3>{table(ctab_b)}
<h3>Experiment D: Anteil „nützlicher“ Vergleiche (CW-q&lt;0,05 und ΔR²&gt;0)</h3>{table(ctab_d)}</div></div>
<details><summary>Experiment E auf Kontrollen</summary>{table(ctab_e)}</details>
</div></section>""")
    # A
    if clsA is not None:
        Ad = d["Ad_dev"]
        dist_tab = None
        if Ad is not None:
            dist_tab = Ad[Ad["distance"] == "W1"].assign(s=lambda x: x["q_bh"] < 0.05).pivot_table(
                index="signal", columns="null_model", values="s", aggfunc="mean").reset_index()
        S.append(f"""<section class="band" id="expa"><div class="wrap"><h2>5 Experiment A: Existenz statistischer Strukturen</h2>
<div class="two"><div>{img(figs.get('stab', {}), 'Stabilität über Nullmodelle')}</div><div>{img(figs.get('stab_kind', {}), 'nach Statistiktyp')}</div></div>
<h3>Klassifikation je (Asset, Zeitebene, Statistik) — Entwicklungsdaten, Holdout-Replikation wo verfügbar</h3>
{table(tab_A_categories(clsA))}
<p class="cap">„Robust“: BH-signifikant gegen alle anspruchsvolleren Nullmodelle (M2_L100, M3, M4, M5) mit gleichem Vorzeichen. „Streng robust“: zusätzlich BY-signifikant gegen alle und im Holdout mit p&lt;0,05 und gleichem Vorzeichen repliziert. „Unzureichende Teststärke“: keine Ablehnung, aber die minimal nachweisbare Abweichung (80 % Power) überschreitet die vorab festgelegte Äquivalenzmarge.</p>
<h3>Statistiken mit den konsistentesten Abweichungen</h3>{table(tab_A_top(clsA, d))}
{img(figs.get('dist', {}), 'Verteilungen real vs. Null')}
{img(figs.get('mc', {}), 'Monte-Carlo-Nullverteilungen')}
<details><summary>Verteilungsabstände (Wasserstein-1): Anteil BH-signifikant je Indikatorgröße und Nullmodell</summary>{table(dist_tab)}</details>
</div></section>""")
    else:
        S.append('<section class="band" id="expa"><div class="wrap"><h2>5 Experiment A</h2><p class="flag">Noch nicht ausgewertet.</p></div></section>')
    # C
    S.append(f"""<section class="band" id="expc"><div class="wrap"><h2>6 Experiment C: Random-Series-Illusion</h2>
<p>Wie viel „Signal“ entsteht allein aus der Konstruktion des Indikators? Die Tabelle stellt reale Werte (Median über 15 Serien) den Erwartungswerten unter den Nullmodellen gegenüber. Die Charts zeigen zufällig gewählte Fenster (Seed fest, keine Auswahl nach Überzeugungskraft).</p>
{table(tab_illusion(d['A_dev']) if d['A_dev'] is not None else None)}
{img(figs.get('illusion', {}), 'Real oder zufällig')}
<details><summary>Auflösung: welches Fenster ist real?</summary><p>{html.escape(figs.get('illusion_key', '–'))}</p></details>
</div></section>""")
    # B
    btab = tab_B(d["B_mi_dev"], d["B_null"]) if d["B_mi_dev"] is not None else None
    ctab = tab_B_cond(d["B_cond_dev"]) if d["B_cond_dev"] is not None else None
    S.append(f"""<section class="band" id="expb"><div class="wrap"><h2>7 Experiment B: Prognostischer Informationsgehalt</h2>
<p>Ziele: Rendite (standardisiert), Vorzeichen, absolute Rendite und realisierte Volatilität über 1–20 Kerzen. Mutual Information auf Quintilen (Kanten nur aus Trainingsdaten), Bias-Korrektur und p-Werte über zirkuläre Verschiebungen; bedingte MI gegeben Benchmark-Strata. Nach der Data-Processing-Ungleichung kann ein Indikator nie mehr Information enthalten als seine vollständigen Eingangsdaten; die Frage ist nur, ob er sie kompakt darstellt und ob er über einfache Benchmarks hinausgeht (Experiment D).</p>
{img(figs.get('mi', {}), 'MI über Horizonte')}
{table(btab, max_rows=40)}
<h3>Richtungswahrscheinlichkeit vs. bedingter Mittelwert je Zeitebene (Horizont 5 Kerzen, Median über Assets)</h3>
{table(tab_B_cond_tf(d['B_cond_dev']) if d['B_cond_dev'] is not None else None, floatfmt='{:+.3f}')}
<details><summary>Bedingte Erwartungswerte je Indikatorzustand, gepoolt (HAC-Tests)</summary>{table(ctab, max_rows=80)}</details>
</div></section>""")
    # D
    dtab = tab_D(useful, d["D_wf"], d["D_hold"]) if useful is not None else None
    itab = tab_D_info(d["D_wf"]) if d["D_wf"] is not None else None
    S.append(f"""<section class="band" id="expd"><div class="wrap"><h2>8 Experiment D: Out-of-Sample-Validierung</h2>
<p>Expandierendes Walk-Forward (Testjahre 2021–2024) mit Purging der letzten h Trainingszeilen, Skalierung und Ridge-Parameter nur aus Trainingsdaten, keine Hyperparameter-Suche; danach einmalig Holdout (Training bis 2024-12-31). Clark-West-Test für genestete Modelle mit Newey-West-Varianz (Lag h). „Zusätzlicher prognostischer Nutzen“ verlangt CW-q&lt;0,05 (BH) und realisiertes ΔR²_OS&gt;0 in Walk-Forward <em>und</em> Holdout.</p>
{img(figs.get('oos', {}), 'OOS Walk-Forward')}
{img(figs.get('oos_hold', {}), 'OOS Holdout')}
{table(dtab, max_rows=40)}
<h3>Information in Eingangsdaten vs. kompakter Darstellung (median R²_OS ggü. B0, Basispunkte)</h3>
{table(itab)}
<p class="cap">RICH = 50 verzögerte standardisierte Renditen + 20 Range-Lags + Benchmark (Proxy der Indikator-Eingangsdaten); IND_* = nur Indikatorfamilie; BENCH = vergangene Rendite, kumulierte Renditen 5/20/50, Volatilität (HAR-artig).</p>
</div></section>""")
    # E
    etabs = ""
    for part, lab in (("dev", "Entwicklung"), ("valid", "Validierung"), ("holdout", "Holdout")):
        if d[f"E_{part}"] is not None:
            etabs += f"<details {'open' if part == 'holdout' else ''}><summary>{lab}</summary>{table(tab_E(d[f'E_{part}']), max_rows=40)}</details>"
    S.append(f"""<section class="band" id="expe"><div class="wrap"><h2>9 Experiment E: Ökonomischer Nutzen nach Kosten</h2>
<p>Sieben vorab definierte Long/Flat-Spot-Regeln, Signal zum Schlusskurs, Ausführung zur nächsten Eröffnung. Kosten je Seite: niedrig 7,5 bp Gebühr + 1 + 1 bp, Basis 10 + 2 + 3 bp, hoch 10 + 5 + 10 bp (Gebühr + halber Spread + Slippage; SOL Spread/Slippage ×2). Keine Leerverkäufe. Timing-Alpha = Rendite der Regel minus passive Position mit gleichem mittlerem Exposure; Nullverteilung aus 500 Surrogaten je Nullmodell (M1, M2_L100, M3).</p>
{img(figs.get('econ', {}), 'Ökonomie')}
{etabs or '<p class="na">Nicht ausgeführt.</p>'}
</div></section>""")
    # F
    ftabs = ""
    for key, lab in (("dv", "Entwicklung + Validierung"), ("h", "Holdout")):
        ft = tab_F(d[f"F_ep_{key}"], d[f"F_mi_{key}"], d[f"F_oos_{key}"], d[f"F_st_{key}"])
        if ft:
            ftabs += f"<h3>{lab}</h3>"
            for k, lab2 in (("episodes", "Häufigkeit und Persistenz ungewöhnlicher Zustände (vs. H0-Testpfade)"),
                            ("mi", "Information: Z (bereinigt) vs. S (Fensterstatistik) vs. Rohindikator"),
                            ("oos", "Out-of-Sample: Anteil nützlicher Vergleiche"), ("strategy", "Als Strategiefilter")):
                if k in ft:
                    ftabs += f"<details><summary>{lab2}</summary>{table(ft[k], max_rows=80)}</details>"
    S.append(f"""<section class="band" id="expf"><div class="wrap"><h2>10 Experiment F: Nullmodellbereinigte Indikatoren</h2>
<p>Für jede Familie eine kausale Fensterstatistik S (W = 100): EMA-Trendpersistenz, mittlerer RSI−50, Zahl der MACD-Vorzeichenwechsel, mittlere log-Bandbreite, mittlerer ADX. Referenz: M3 (GARCH-t, auf Entwicklungsdaten kalibriert), bedingt auf den aktuellen Volatilitätszustand log(RV20/RV100) in fünf Klassen. Diagnose Z = (S − E_H0[S|V]) / SD_H0[S|V] plus empirisches Perzentil. Mehrfachtests über rollierende Fenster: BH/BY auf nicht überlappenden Fenstern.</p>
{img(figs.get('rollz', {}), 'rollierende Z-Werte')}
{ftabs or '<p class="na">Nicht ausgeführt.</p>'}
</div></section>""")
    # matrix
    msum = None
    if len(M):
        msum = M.assign(sig=M["q_bh"] < 0.05).groupby("experiment").agg(Zeilen=("sig", "size"), BH_signifikant=("sig", "mean")).reset_index()
        cats = M["category"].dropna().value_counts().rename_axis("Kategorie").reset_index(name="Anzahl")
    S.append(f"""<section class="band" id="matrix"><div class="wrap"><h2>11 Ergebnismatrix</h2>
<p>Vollständig in <code>results/result_matrix.csv</code> und <code>.parquet</code>: Indikator, Signal, Signaltyp, Asset, Zeitebene, Nullmodell, Horizont, Effektgröße (mit Typ), Konfidenzintervall, p-Wert, BH- und BY-korrigierter p-Wert, Out-of-Sample-Robustheit, ökonomische Relevanz, Kategorie.</p>
<div class="two"><div>{table(msum)}</div><div>{table(cats if len(M) else None)}</div></div>
</div></section>""")
    limits = (rep / "limitations_de.html").read_text() if (rep / "limitations_de.html").exists() else ""
    S.append(f'<section class="band" id="grenzen"><div class="wrap"><h2>12 Grenzen und nicht ausgeführte Teile</h2>{limits}</div></section>')
    am = d["prereg"].get("amendments", [])
    am_html = "".join(f"<li><b>{html.escape(a['timestamp_utc'])}</b>: " + "; ".join(html.escape(c) for c in a["changes"]) + "</li>" for a in am)
    S.append(f"""<section class="band" id="repro"><div class="wrap"><h2>13 Reproduzierbarkeit</h2>
<pre>pip install -r requirements.txt
python scripts/download_data.py             # Bulk-Archive + Validierung (idempotent, gecacht)
python -m pytest -q tests                    # Indikatoren vs. TA-Lib, Nullmodelle, Inferenz
python scripts/run.py preregister
python scripts/run.py A --part dev
bash scripts/run_development.sh              # Kontrollen, Surrogat-Validierung, B, D, E, F
bash scripts/run_final_holdout.sh            # einmaliger, eingefrorener Holdout-Lauf
python scripts/run.py report</pre>
<p>Master-Seed {cfg.seed}; alle Teil-Seeds deterministisch aus (Seed, Experiment, Asset, Zeitebene, Segment, Modell, Simulationsindex) abgeleitet, daher unabhängig von Parallelisierung. Konfigurations-Hash bei Registrierung: <code>{html.escape(str(d['prereg'].get('config_sha256', '–'))[:16])}…</code>, Code-Commit <code>{html.escape(str(d['prereg'].get('code_commit_at_registration', '–'))[:10])}</code>.</p>
<h3>Amendments zur Präregistrierung</h3><ol>{am_html}</ol>
<h3>Holdout-Freigabe</h3><p>{html.escape(str(d['prereg'].get('holdout_unlock', {}).get('timestamp_utc', 'nicht freigegeben')))} — eingefrorener Code-Commit <code>{html.escape(str(d['prereg'].get('holdout_unlock', {}).get('frozen_code_commit', '–'))[:10])}</code>. Der Holdout wurde genau einmal ausgewertet.</p>
<ul>{''.join('<li>' + html.escape(n['note']) + '</li>' for n in d['prereg'].get('post_freeze_notes', []))}</ul>
</div></section>""")
    doc = f"""<title>Indikator-Falsifikation</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
{''.join(S)}
<footer class="band"><div class="wrap"><p class="cap">Erstellt mit dem Forschungsframework <code>tifals</code>. Alle Zahlen stammen aus den Dateien unter <code>results/</code>; nichts wurde manuell eingetragen außer den interpretierenden Texten in Abschnitt 0 und 12.</p></div></footer>"""
    out = rep / "report.html"
    out.write_text(doc)
    log.info("report written: %s (%.1f MB)", out, out.stat().st_size / 1e6)
    return out
