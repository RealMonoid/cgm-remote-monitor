#!/usr/bin/env python
"""Write report/ERGEBNISSE.md: every aggregated number of the study, generated from results/ only.

Usage: python scripts/write_results_md.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tifals.config import load_config  # noqa: E402
from tifals.experiments.controls import CONTROL_TRUTH  # noqa: E402
from tifals.nulls.models import MODEL_DESCRIPTIONS  # noqa: E402
from tifals.report import build as B  # noqa: E402
from tifals.stats.montecarlo import bh  # noqa: E402

TFS = ["5m", "15m", "1h", "4h", "1d"]
OUT: list[str] = []


# ----------------------------------------------------------------------------- formatting
def num(v, digits=3, pct=False, signed=False):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "–"
    if isinstance(v, (bool, np.bool_)):
        return "ja" if v else "nein"
    if isinstance(v, (int, np.integer)):
        return f"{int(v):,}".replace(",", ".")
    if isinstance(v, (float, np.floating)):
        if pct:
            s = f"{100 * v:+.1f} %" if signed else f"{100 * v:.1f} %"
        elif abs(v) >= 1000:
            s = f"{v:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")
            return s
        else:
            s = f"{v:+.{digits}g}" if signed else f"{v:.{digits}g}"
        return s.replace(".", ",")
    return str(v)


def md_table(df: pd.DataFrame, digits=3, pct_cols=(), index=False) -> str:
    if df is None or len(df) == 0:
        return "_keine Daten_\n"
    if index:
        df = df.reset_index()
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        cells = []
        for c, v in zip(df.columns, r.to_numpy()):
            cells.append(num(v, digits, pct=str(c) in pct_cols).replace("|", "/"))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def tf_sort(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Sort with timeframes in natural order (5m < 15m < 1h < 4h < 1d)."""
    x = df.copy()
    if "timeframe" in x.columns:
        x["_tf"] = x["timeframe"].map({tf: i for i, tf in enumerate(TFS)})
        by = ["_tf" if b == "timeframe" else b for b in by]
    return x.sort_values(by).drop(columns=["_tf"], errors="ignore")


def h(level, text):
    OUT.append("\n" + "#" * level + " " + text + "\n")


def p(text=""):
    OUT.append(text + "\n\n")


def t(df, **kw):
    OUT.append("\n" + md_table(df, **kw) + "\n")


def html_to_md(src: str) -> str:
    """Small converter for the hand-written conclusions fragment (kpi tiles, lists, one table)."""
    import re
    x = re.sub(r'<div class="kpi"><b>(.*?)</b><span>(.*?)</span></div>', r"\n- **\1** — \2", src, flags=re.S)
    x = re.sub(r"<sub>(.*?)</sub>", r"_\1", x)

    def table(mt):
        rows = re.findall(r"<tr>(.*?)</tr>", mt.group(0), flags=re.S)
        out = []
        for i, r in enumerate(rows):
            cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd]>(.*?)</t[hd]>", r, flags=re.S)]
            out.append("| " + " | ".join(cells) + " |")
            if i == 0:
                out.append("|" + "|".join("---" for _ in cells) + "|")
        return "\n\n" + "\n".join(out) + "\n\n"
    x = re.sub(r"<table>.*?</table>", table, x, flags=re.S)
    x = re.sub(r"<h3>(.*?)</h3>", r"\n### \1\n", x)
    x = re.sub(r"<b>(.*?)</b>", r"**\1**", x)
    x = re.sub(r"<em>(.*?)</em>", r"*\1*", x)
    x = re.sub(r"<li>", "\n- ", x)
    x = re.sub(r"</p>", "\n\n", x)
    x = re.sub(r"<[^>]+>", "", x)
    x = x.replace("&amp;", "&").replace("&gt;", ">").replace("&lt;", "<")
    x = re.sub(r"[ \t]+\n", "\n", x)
    x = re.sub(r"\n{3,}", "\n\n", x)
    return x.strip()


# ----------------------------------------------------------------------------- content
def main():
    cfg = load_config()
    d = B.load_all(cfg)
    R = cfg.path("results")
    prereg = d["prereg"]
    cls = B.classify_A(cfg, d)
    useful = B.predictive_useful(d["D_wf"], d["D_hold"])

    h(1, "Ergebnisse der Falsifikationsstudie — alle Zahlen")
    p("Diese Datei wird vollständig aus den Dateien unter `results/` erzeugt (`python scripts/write_results_md.py`). "
      "Sie listet alle aggregierten Kennzahlen der Experimente A–F, der Kontrollen und der Datenprüfung. Die "
      f"Einzelergebnisse (je Asset, Zeitebene, Statistik, Nullmodell, Horizont; {num(len(pd.read_parquet(R / 'result_matrix.parquet', columns=['experiment'])))} Zeilen) stehen in "
      "`results/result_matrix.csv` bzw. `.parquet`; der interpretierende Bericht ist `report/report.html`.")
    p("Zahlenformat: Dezimalkomma; „pp“ = Prozentpunkte; „bp“ = Basispunkte (1/10 000); „mbit“ = Millibit. "
      "Segmente: **Entwicklung** bis 2022-12-31, **Validierung** 2023–2024, **Holdout** 2025-01-01 bis 2026-11-30.")

    # ------------------------------------------------------------------ 0 summary
    h(2, "0. Kernergebnisse auf einen Blick")
    A, Ah = d["A_dev"], d["A_hold"]
    cats = cls["category"].value_counts()
    rob = cls[cls["category"] == "robust_vs_advanced_nulls"]
    ill = B.tab_illusion(A).set_index("Statistik")
    k = ["asset", "timeframe", "signal", "null_model"]
    m = A.merge(Ah, on=k, suffixes=("_d", "_h"))
    m["dev_rej"] = m["q_bh_d"] < 0.05
    m["repl"] = (m["p_value_h"] < 0.05) & (np.sign(m["effect_z_d"]) == np.sign(m["effect_z_h"]))
    u_tgt = {tg: useful[useful["target"] == tg] for tg in ("ret", "sign", "absret", "rv")}
    Eh = d["E_holdout"][d["E_holdout"]["rule"] != "BUY_HOLD"].copy()
    for mm in ("M1", "M2_L100", "M3"):
        Eh[f"q_{mm}"] = bh(Eh[f"timing_alpha_ann_p_{mm}"].to_numpy())
    raw_ok = (Eh[[f"timing_alpha_ann_p_{mm}" for mm in ("M1", "M2_L100", "M3")]].max(axis=1) < 0.05) & (Eh["net_timing_alpha_base_ann"] > 0)
    bh_ok = (Eh[[f"q_{mm}" for mm in ("M1", "M2_L100", "M3")]].max(axis=1) < 0.05) & (Eh["net_timing_alpha_base_ann"] > 0)
    rows = [
        ("Zeitreihen", "15 (BTC, ETH, SOL × 5m, 15m, 1h, 4h, 1d)"),
        ("Validierte Kerzen", num(int(d["quality"]["n_bars"].sum()))),
        ("Statistiken je Serie (Experiment A)", "156 + 10 Verteilungsabstände × 3 Maße"),
        ("Fälle Serie × Statistik (Klassifikation A)", num(len(cls))),
        ("ADX > 25: Zeitanteil real / Gauß-RW (M0) / Permutation (M1) / GARCH (M3)",
         " / ".join(num(ill.loc["adx_frac_trend", c], pct=True) for c in ["real (Median 15 Serien)", "M0: E_H0 (Median)", "M1: E_H0 (Median)", "M3: E_H0 (Median)"])),
        ("EMA20-„Support/Widerstand“ hält 5 Kerzen: real / M0",
         " / ".join(num(ill.loc["ema20_sr_hold_prob", c], pct=True) for c in ["real (Median 15 Serien)", "M0: E_H0 (Median)"])),
        ("RSI > 70 Zeitanteil: real / M0",
         " / ".join(num(ill.loc["rsi_frac_high", c], pct=True) for c in ["real (Median 15 Serien)", "M0: E_H0 (Median)"])),
        ("Klassifikation A: keine belastbare Abweichung", num(int(cats.get("no_reliable_deviation", 0)))),
        ("Klassifikation A: unzureichende Teststärke", num(int(cats.get("insufficient_power", 0)))),
        ("Klassifikation A: nur gegenüber einfachen Nullmodellen", num(int(cats.get("only_vs_simple_nulls", 0)))),
        ("Klassifikation A: gegenüber einzelnen anspruchsvolleren", num(int(cats.get("partial_vs_advanced_nulls", 0)))),
        ("Klassifikation A: robust gegenüber allen anspruchsvolleren", f"{len(rob)} (5m: {int((rob.timeframe == '5m').sum())}, 15m: {int((rob.timeframe == '15m').sum())}, 1h: {int((rob.timeframe == '1h').sum())}, 4h: {int((rob.timeframe == '4h').sum())}, 1d: {int((rob.timeframe == '1d').sum())})"),
        ("davon streng robust (BY + Holdout-Replikation)", num(int(cls["strict_robust"].sum()))),
        ("Holdout-Replikation der in der Entwicklung BH-abgelehnten Tests (p<0,05, gleiches Vorzeichen)",
         f"{num(m[m.dev_rej].repl.mean(), pct=True)} (Basisrate bei nicht abgelehnten: {num(((m.p_value_h < 0.05) & ~m.dev_rej).sum() / (~m.dev_rej).sum(), pct=True)})"),
        ("D: Zusatznutzen in Walk-Forward UND Holdout — Rendite", f"{int(u_tgt['ret'].useful.sum())} von {len(u_tgt['ret'])}"),
        ("D: … Richtung (Vorzeichen)", f"{int(u_tgt['sign'].useful.sum())} von {len(u_tgt['sign'])}"),
        ("D: … absolute Rendite", f"{int(u_tgt['absret'].useful.sum())} von {len(u_tgt['absret'])}"),
        ("D: … realisierte Volatilität", f"{int(u_tgt['rv'].useful.sum())} von {len(u_tgt['rv'])}"),
        ("E: Holdout-Regeln mit BH-signifikantem Netto-Timing-Alpha (alle 3 Nullmodelle)", f"{int(bh_ok.sum())} von {len(Eh)}"),
        ("E: … nur roh (p<0,05 ohne Mehrfachtest-Korrektur)", f"{int(raw_ok.sum())} von {len(Eh)}: " + ", ".join(Eh[raw_ok].apply(lambda r: f"{r['asset']} {r['timeframe']} {r['rule']}", axis=1))),
    ]
    t(pd.DataFrame(rows, columns=["Kennzahl", "Wert"]))

    # ------------------------------------------------------------------ 1 data
    h(2, "1. Daten und Datenqualität")
    q = d["quality"]
    qc = ["symbol", "timeframe", "n_raw_rows", "n_bars", "first_open", "last_open", "n_missing_bars", "pct_missing", "n_gaps",
          "n_duplicate_rows", "n_misaligned_timestamps", "n_incomplete_or_after_cutoff", "n_ohlc_inconsistent", "n_nonpositive",
          "n_zero_trade_bars_removed", "n_return_outliers_flagged", "n_flat_bars_H_eq_L", "n_microsecond_timestamps_converted",
          "rest_max_rel_dev"]
    t(q[qc])
    p("Größte Lücken und Ausreißer je Serie: `results/data_quality/data_quality.json`.")
    h(3, "Konsistenz 5m → gröbere Zeitebenen")
    t(d["xtf"], digits=7)

    # ------------------------------------------------------------------ 2 nulls
    h(2, "2. Nullmodelle")
    t(pd.DataFrame([(k_, v) for k_, v in MODEL_DESCRIPTIONS.items()], columns=["Modell", "Konstruktion"]))
    h(3, "Surrogat-Validierung: Anteil der 15 Serien, in denen die reale Eigenschaft im 95 %-Band der Surrogate liegt")
    S = d["surr"]
    sv = S.pivot_table(index=["group", "property"], columns="null_model", values="preserved", aggfunc="mean")
    sv = sv[[c for c in ["M0", "M1", "M2_L10", "M2_L100", "M2_L500", "M3", "M4", "M5"] if c in sv.columns]]
    t(sv.reset_index(), pct_cols=list(sv.columns))
    h(3, "Reale Werte der validierten Eigenschaften (Median über 15 Serien)")
    t(S[S.null_model == "M0"].groupby("property")["real"].median().reset_index())
    h(3, "GARCH-Kalibrierung (Entwicklungsdaten)")
    t(d["garch"][["asset", "timeframe", "model", "n_train", "mu", "omega", "alpha", "gamma", "beta", "nu", "persistence", "converged"]], digits=4)

    # ------------------------------------------------------------------ 3 controls
    h(2, "3. Negative und positive Kontrollen")
    t(pd.DataFrame([(k_, v) for k_, v in CONTROL_TRUTH.items()], columns=["Kontrolle", "wahrer Prozess"]))
    C = d["ctrl_A"]
    models = ["M0", "M1", "M2_L10", "M2_L100", "M2_L500", "M3", "M4", "M5"]
    h(3, "Experiment A: Anteil BH-signifikanter Statistiken je Kontrolle und Nullmodell")
    t(C.assign(r=C.q_bh < 0.05).pivot_table(index="asset", columns="null_model", values="r", aggfunc="mean")[models].reset_index(), pct_cols=models)
    h(3, "Experiment A: Anteil roher p < 0,05")
    t(C.assign(r=C.p_value < 0.05).pivot_table(index="asset", columns="null_model", values="r", aggfunc="mean")[models].reset_index(), pct_cols=models)
    cb = pd.read_csv(R / "controls" / "B_mi_devcontrols.csv")
    cb = cb[cb.indicator != "BENCH"].copy()
    cb["q"] = cb.groupby("asset")["p_value"].transform(lambda x: bh(x.to_numpy()))
    cb["qc"] = cb.groupby("asset")["p_cmi"].transform(lambda x: bh(x.to_numpy()))
    h(3, "Experiment B: Anteil BH-signifikanter MI (Indikatormerkmale) je Ziel")
    tb = cb.assign(s=cb.q < 0.05).pivot_table(index="asset", columns="target", values="s", aggfunc="mean")
    t(tb.reset_index(), pct_cols=list(tb.columns))
    h(3, "Experiment B: Anteil BH-signifikanter bedingter MI (Verschiebungs-Nullmodell)")
    tc = cb.assign(s=cb.qc < 0.05).pivot_table(index="asset", columns="target", values="s", aggfunc="mean")
    t(tc.reset_index(), pct_cols=list(tc.columns))
    cd = pd.read_csv(R / "controls" / "D_walkforwardcontrols.csv")
    cd["useful"] = (cd.q_bh < 0.05) & (cd.delta_r2 > 0)
    h(3, "Experiment D: Anteil nützlicher Vergleiche (CW-q < 0,05 und ΔR² > 0) je Vergleichsbasis")
    td = cd.pivot_table(index=["asset", "restricted"], columns="target", values="useful", aggfunc="mean")
    t(td.reset_index(), pct_cols=list(td.columns))
    ce = pd.read_csv(R / "controls" / "E_devcontrols.csv")
    h(3, "Experiment E auf Kontrollen")
    t(ce[ce.rule != "BUY_HOLD"][["asset", "rule", "timing_alpha_ann", "timing_alpha_ann_p_M1", "timing_alpha_ann_p_M3", "sharpe_gross", "sharpe_net_base"]])

    # ------------------------------------------------------------------ 4 A
    h(2, "4. Experiment A — Existenz statistischer Strukturen")
    for lab, df_ in (("Entwicklung", A), ("Holdout", Ah)):
        h(3, f"Anteil BH-signifikanter Statistiken je Indikatorfamilie und Nullmodell — {lab}")
        x = df_.assign(r=df_.q_bh < 0.05).pivot_table(index="indicator", columns="null_model", values="r", aggfunc="mean")[models]
        t(x.reset_index(), pct_cols=models)
        h(3, f"Anteil BH-signifikanter Statistiken je Zeitebene und Nullmodell — {lab}")
        x = df_.assign(r=df_.q_bh < 0.05).pivot_table(index="timeframe", columns="null_model", values="r", aggfunc="mean").reindex(TFS)[models]
        t(x.reset_index(), pct_cols=models)
        h(3, f"Anteil BY-signifikanter Statistiken je Zeitebene und Nullmodell — {lab}")
        x = df_.assign(r=df_.q_by < 0.05).pivot_table(index="timeframe", columns="null_model", values="r", aggfunc="mean").reindex(TFS)[models]
        t(x.reset_index(), pct_cols=models)
    h(3, "Klassifikation je Indikatorfamilie")
    t(B.tab_A_categories(cls))
    h(3, "Klassifikation je Zeitebene")
    t(cls.groupby(["timeframe", "category"]).size().unstack(fill_value=0).reindex(TFS).rename(columns=B.CATEGORY_DE).reset_index())
    h(3, "Klassifikation je Asset und Zeitebene")
    t(cls.groupby(["asset", "timeframe", "category"]).size().unstack(fill_value=0).rename(columns=B.CATEGORY_DE).reset_index())
    h(3, "Klassifikation je Statistiktyp")
    t(cls.groupby(["kind", "category"]).size().unstack(fill_value=0).rename(columns=B.CATEGORY_DE).reset_index())
    h(3, "Alle robusten Fälle (gegen M2_L100, M3, M4, M5 abgelehnt, gleiches Vorzeichen)")
    rr = rob[["asset", "timeframe", "indicator", "signal", "kind", "z_M0", "z_M1", "z_M3", "z_M5", "min_abs_z_advanced",
              "rejected_models_by", "holdout_replicated", "strict_robust"]]
    rr = tf_sort(rr, ["timeframe", "indicator", "signal", "asset"])
    t(rr, digits=3)
    h(3, "Holdout-Replikation der in der Entwicklung BH-abgelehnten Tests je Zeitebene und Nullmodell")
    rep = m[m.dev_rej].groupby(["timeframe", "null_model"])["repl"].mean().unstack().reindex(TFS)
    rep = rep[[c for c in models if c in rep.columns]]
    t(rep.reset_index(), pct_cols=list(rep.columns))
    cnt = m[m.dev_rej].groupby(["timeframe", "null_model"]).size().unstack().reindex(TFS)
    cnt = cnt[[c for c in models if c in cnt.columns]].fillna(0).astype(int)
    p("Anzahl der zugrunde liegenden Ablehnungen:")
    t(cnt.reset_index())
    p(f"Vorzeichen-Übereinstimmung Entwicklung/Holdout unter den Ablehnungen: {num((np.sign(m.effect_z_d) == np.sign(m.effect_z_h))[m.dev_rej].mean(), pct=True)}.")
    h(3, "Statistiken nach Konsistenz über die 15 Serien (Top 60)")
    t(B.tab_A_top(cls, d, n=60))
    h(3, "Verteilungsabstände: Anteil BH-signifikant je Indikatorgröße, Maß und Nullmodell (Entwicklung)")
    Ad = d["Ad_dev"]
    x = Ad.assign(s=Ad.q_bh < 0.05).pivot_table(index=["signal", "distance"], columns="null_model", values="s", aggfunc="mean")[models]
    t(x.reset_index(), pct_cols=models)

    # ------------------------------------------------------------------ 5 C
    h(2, "5. Experiment C — Random-Series-Illusion")
    p("Reale Werte (Median über 15 Serien, Entwicklung) und Erwartungswerte unter den Nullmodellen; letzte Spalten: Zahl der Serien, deren realer Wert außerhalb des zentralen 95 %-Bandes liegt.")
    t(B.tab_illusion(A))
    h(3, "Dieselben Statistiken je Zeitebene (Median über Assets): real vs. M0")
    sel = list(B.ILLUSION_STATS)
    g = A[(A.signal.isin(sel)) & (A.null_model == "M0")].groupby(["signal", "timeframe"])[["observed", "null_mean"]].median().unstack()
    g.columns = [f"{'real' if a == 'observed' else 'M0'} {b}" for a, b in g.columns]
    order = [f"{w} {tf}" for tf in TFS for w in ("real", "M0")]
    t(g[[c for c in order if c in g.columns]].reset_index())
    p(f"Zufällig gewähltes Chart-Fenster (Seed fest): Auflösung im Bericht, Abbildung „Welche Reihe ist real?“.")

    # ------------------------------------------------------------------ 6 B
    h(2, "6. Experiment B — prognostischer Informationsgehalt")
    for lab, mi, nul in (("Entwicklung", d["B_mi_dev"], d["B_null"]), ("Holdout", d["B_mi_holdout"], None)):
        h(3, f"Mutual Information je Familie und Ziel — {lab}")
        t(B.tab_B(mi, nul), pct_cols=["Anteil MI signifikant (BH)", "Anteil CMI|Benchmark sign. (BH)", "Median Anteil an H(Y)"])
    for lab, C_ in (("Entwicklung", d["B_cond_dev"]), ("Holdout", d["B_cond_holdout"])):
        for hh in (1, 5, 20):
            h(3, f"Richtungswahrscheinlichkeit und Mittelwert je Zustand und Zeitebene, Horizont {hh} — {lab}")
            t(B.tab_B_cond_tf(C_, hh), digits=3)
    h(3, "Replikation der Zustandseffekte auf die Richtung (Horizont 5): Entwicklung vs. Holdout")
    td_ = B.tab_B_cond_tf(d["B_cond_dev"], 5).set_index("Zustand")
    th_ = B.tab_B_cond_tf(d["B_cond_holdout"], 5).set_index("Zustand")
    rows = []
    for tf in TFS:
        c_ = f"ΔP(up) in Prozentpunkten {tf}"
        a_, b_ = td_[c_], th_[c_]
        rows.append({"Zeitebene": tf, "gleiches Vorzeichen": f"{int((np.sign(a_) == np.sign(b_)).sum())} von {len(a_)}",
                     "Korrelation": float(np.corrcoef(a_, b_)[0, 1])})
    t(pd.DataFrame(rows))
    h(3, "Bedingte Erwartungswerte gepoolt (HAC-Tests, Entwicklung)")
    t(B.tab_B_cond(d["B_cond_dev"]), pct_cols=["Anteil sign. (BH)", "Anteil Differenz > 0"])

    # ------------------------------------------------------------------ 7 D
    h(2, "7. Experiment D — Out-of-Sample-Validierung")
    p("„Nützlich“ = Clark-West-q (BH) < 0,05 **und** realisiertes ΔR²_OS > 0 für Benchmark + Indikator gegenüber Benchmark. „In beiden“ = Walk-Forward (Testjahre 2021–2024) und Holdout.")
    t(B.tab_D(useful, d["D_wf"], d["D_hold"]), pct_cols=["CW sign. & ΔR²>0 (Walk-Forward)", "… im Holdout", "in beiden"])
    h(3, "Nützlich in beiden Segmenten: Anzahl je Zeitebene, Ziel und Familie (je Zelle max. 15 = 3 Assets × 5 Horizonte)")
    x = useful[useful.useful].groupby(["timeframe", "target", "indicator"]).size().unstack(fill_value=0)
    t(x.reset_index())
    for lab, D_ in (("Walk-Forward", d["D_wf"]), ("Holdout", d["D_hold"])):
        h(3, f"Median R²_OS gegenüber B0 (Basispunkte) — {lab}")
        t(B.tab_D_info(D_).round(2))
    h(3, "Kennzahlen")
    s5 = d["D_hold"][(d["D_hold"].target == "sign") & (d["D_hold"].restricted == "BENCH") & (d["D_hold"].timeframe.isin(["5m", "15m"]))]
    rvu = useful[(useful.target == "rv") & useful.useful]
    w = d["D_wf"][(d["D_wf"].restricted == "BENCH") & (d["D_wf"].q_bh < 0.05) & (d["D_wf"].delta_r2 > 0)]
    kr = [("Richtung 5m/15m Holdout: median ΔR²_OS (bp)", 1e4 * s5.delta_r2.median()),
          ("Richtung 5m/15m Holdout: median AUC Benchmark", s5.auc_restricted.median()),
          ("Richtung 5m/15m Holdout: median AUC Benchmark + Indikator", s5.auc_unrestricted.median()),
          ("Volatilität, nützlich in beiden: median ΔR²_OS Walk-Forward (bp)", 1e4 * rvu.delta_r2.median()),
          ("Volatilität, nützlich in beiden: median ΔR²_OS Holdout (bp)", 1e4 * rvu.delta_r2_hold.median()),
          ("Walk-Forward-nützliche Vergleiche mit positivem ΔR² in allen Testjahren", (w.n_folds_positive == w.n_folds).mean()),
          ("… mittlerer Anteil positiver Testjahre", (w.n_folds_positive / w.n_folds).mean())]
    t(pd.DataFrame(kr, columns=["Kennzahl", "Wert"]), digits=4)
    h(3, "Alle in beiden Segmenten nützlichen Vergleiche")
    x = useful[useful.useful][["asset", "timeframe", "target", "horizon", "comparison", "delta_r2", "delta_r2_ci_lo", "delta_r2_ci_hi",
                               "q_bh", "delta_r2_hold", "q_bh_hold", "delta_r2_bp_by_fold"]]
    x = tf_sort(x, ["timeframe", "target", "asset", "horizon"])
    t(x, digits=3)

    # ------------------------------------------------------------------ 8 E
    h(2, "8. Experiment E — ökonomischer Nutzen nach Kosten")
    p("Long/Flat-Spot-Regeln, Signal zum Schlusskurs, Ausführung zur nächsten Eröffnung. Kosten je Seite (Gebühr + halber Spread + Slippage): niedrig 7,5+1+1 bp, Basis 10+2+3 bp, hoch 10+5+10 bp; SOL Spread/Slippage ×2. Timing-Alpha = Rendite der Regel minus passive Position mit gleichem mittlerem Exposure; p-Werte aus 500 Surrogaten je Nullmodell.")
    for part, lab in (("dev", "Entwicklung"), ("valid", "Validierung"), ("holdout", "Holdout")):
        h(3, f"Übersicht je Regel und Zeitebene (Median über 3 Assets) — {lab}")
        t(B.tab_E(d[f"E_{part}"]))
    p("Spalten der folgenden Tabellen: `exposure` mittlere Position (0–1); `turnover_per_year` Positionswechsel pro Jahr; "
      "`sharpe_*` annualisierte Sharpe-Ratio (brutto, netto bei niedrigen/Basis-/hohen Kosten, Buy & Hold); "
      "`ann_ret_net_base` annualisierte Log-Rendite netto; `max_dd_net_base` maximaler Drawdown in Log-Punkten; "
      "`timing_alpha_ann` annualisiertes Timing-Alpha brutto mit 95 %-HAC-Konfidenzintervall (`ci_lo`, `ci_hi`); "
      "`net_timing_alpha_base_ann` nach Basiskosten; `timing_alpha_ann_p_*` Monte-Carlo-p-Wert gegen das Nullmodell (einseitig), "
      "`q_*` BH-korrigiert über alle Regel-Serien-Kombinationen des Segments.")
    for part, lab in (("dev", "Entwicklung"), ("valid", "Validierung"), ("holdout", "Holdout")):
        h(3, f"Alle Regeln je Asset und Zeitebene — {lab}")
        E = d[f"E_{part}"].copy()
        En = E[E.rule != "BUY_HOLD"].copy()
        for mm in ("M1", "M2_L100", "M3"):
            En[f"q_{mm}"] = bh(En[f"timing_alpha_ann_p_{mm}"].to_numpy())
        bhs = E[E.rule == "BUY_HOLD"].set_index(["asset", "timeframe"])["sharpe_gross"]
        En["sharpe_buy_hold"] = bhs.reindex(list(zip(En.asset, En.timeframe))).to_numpy()
        cols = ["asset", "timeframe", "rule", "exposure", "turnover_per_year", "sharpe_gross", "sharpe_net_low", "sharpe_net_base",
                "sharpe_net_high", "sharpe_buy_hold", "ann_ret_net_base", "max_dd_net_base", "timing_alpha_ann", "timing_alpha_ci_lo",
                "timing_alpha_ci_hi", "net_timing_alpha_base_ann", "timing_alpha_ann_p_M1", "q_M1", "timing_alpha_ann_p_M2_L100",
                "q_M2_L100", "timing_alpha_ann_p_M3", "q_M3"]
        t(tf_sort(En[[c for c in cols if c in En.columns]], ["timeframe", "rule", "asset"]), digits=3)

    # ------------------------------------------------------------------ 9 F
    h(2, "9. Experiment F — nullmodellbereinigte Indikatoren")
    for key, lab in (("dv", "Entwicklung + Validierung"), ("h", "Holdout")):
        ft = B.tab_F(d[f"F_ep_{key}"], d[f"F_mi_{key}"], d[f"F_oos_{key}"], d[f"F_st_{key}"])
        h(3, f"Häufigkeit und Persistenz ungewöhnlicher Zustände vs. H0-Testpfade — {lab}")
        t(ft["episodes"])
        ep = d[f"F_ep_{key}"]
        x = ep[ep.statistic == "n_bh_discoveries"]
        p(f"Kombinationen Serie × Familie mit ≥ 1 BH-signifikantem rollierenden Fenster: {int((x.observed >= 1).sum())} von {len(x)}; "
          f"kleinster p-Wert der Anzahl gegenüber H0: {num(x.p_value.min())}.")
        h(3, f"Information: Z (bereinigt) vs. S (Fensterstatistik) vs. Rohindikator — {lab}")
        t(ft["mi"], pct_cols=["share_sig"])
        h(3, f"Out-of-Sample: Anteil nützlicher Vergleiche — {lab}")
        t(ft["oos"], pct_cols=["useful"])
        h(3, f"Als Strategiefilter — {lab}")
        t(ft["strategy"])

    # ------------------------------------------------------------------ 10 matrix
    h(2, "10. Ergebnismatrix")
    M = pd.read_parquet(R / "result_matrix.parquet")
    x = M.assign(sig=M.q_bh < 0.05).groupby("experiment").agg(Zeilen=("sig", "size"), Anteil_BH_signifikant=("sig", "mean")).reset_index()
    t(x, pct_cols=["Anteil_BH_signifikant"])
    x = M["category"].dropna().value_counts().rename_axis("Kategorie").reset_index(name="Anzahl")
    t(x)

    # ------------------------------------------------------------------ 11 answers
    h(2, "11. Antworten auf die Forschungsfragen")
    concl = (ROOT / "report" / "conclusions_de.html").read_text()
    p(html_to_md(concl))

    # ------------------------------------------------------------------ 12 protocol
    h(2, "12. Protokoll")
    p(f"- Präregistrierung: Konfigurations-Hash `{prereg.get('config_sha256', '–')[:16]}…`, Code-Commit `{str(prereg.get('code_commit_at_registration', '–'))[:10]}`.")
    for a in prereg.get("amendments", []):
        p(f"- Amendment {a['timestamp_utc']}: " + " ".join(a["changes"]))
    hu = prereg.get("holdout_unlock", {})
    p(f"- Holdout-Freigabe {hu.get('timestamp_utc', '–')}, eingefrorener Commit `{str(hu.get('frozen_code_commit', '–'))[:10]}`.")
    for n_ in prereg.get("post_freeze_notes", []):
        p(f"- Nach dem Freeze ({n_['timestamp_utc']}): {n_['note']}")

    out = ROOT / "report" / "ERGEBNISSE.md"
    out.write_text("".join(OUT))
    print(f"wrote {out} ({sum(s.count(chr(10)) for s in OUT)} lines)")


if __name__ == "__main__":
    main()
