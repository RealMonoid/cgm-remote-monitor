#!/usr/bin/env python
"""Write the aggregated summary tables of the report to results/summary/*.csv and print them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd  # noqa: E402

from tifals.config import load_config  # noqa: E402
from tifals.report import build as B  # noqa: E402


def main():
    cfg = load_config(sys.argv[1] if len(sys.argv) > 1 else None)
    d = B.load_all(cfg)
    out = cfg.path("results") / "summary"
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    pd.set_option("display.max_rows", 300)
    tabs = {}
    tabs["null_properties"] = B.tab_null_properties(d)
    cls = B.classify_A(cfg, d)
    if cls is not None:
        cls.to_csv(cfg.path("results") / "experiment_A" / "A_classification.csv", index=False)
        tabs["A_categories"] = B.tab_A_categories(cls)
        tabs["A_top"] = B.tab_A_top(cls, d, n=60)
        rob = cls[cls["category"] == "robust_vs_advanced_nulls"].copy()
        rob["sign"] = (rob["z_M3"] > 0).map({True: "+", False: "-"})
        tabs["A_robust_cross_asset"] = (rob.groupby(["indicator", "signal", "timeframe", "sign"]).size()
                                        .rename("n_assets").reset_index().query("n_assets >= 2")
                                        .sort_values(["indicator", "timeframe", "n_assets"], ascending=[True, True, False]))
        tabs["A_category_by_tf"] = cls.groupby(["timeframe", "category"]).size().unstack(fill_value=0)
        tabs["A_category_by_kind"] = cls.groupby(["kind", "category"]).size().unstack(fill_value=0)
    if d["A_dev"] is not None:
        tabs["C_illusion"] = B.tab_illusion(d["A_dev"])
        A = d["A_dev"]
        tabs["A_rej_family_model"] = A.assign(r=A["q_bh"] < 0.05).pivot_table(index="indicator", columns="null_model",
                                                                               values="r", aggfunc="mean")
        tabs["A_rej_tf_model"] = A.assign(r=A["q_bh"] < 0.05).pivot_table(index="timeframe", columns="null_model",
                                                                           values="r", aggfunc="mean")
    if d["A_hold"] is not None:
        Ah = d["A_hold"]
        tabs["A_hold_rej_family_model"] = Ah.assign(r=Ah["q_bh"] < 0.05).pivot_table(
            index="indicator", columns="null_model", values="r", aggfunc="mean")
    if d["B_mi_dev"] is not None:
        tabs["B_mi"] = B.tab_B(d["B_mi_dev"], d["B_null"])
    if d["B_cond_dev"] is not None:
        tabs["B_cond"] = B.tab_B_cond(d["B_cond_dev"])
        for hh in (1, 5, 20):
            tabs[f"B_cond_tf_h{hh}"] = B.tab_B_cond_tf(d["B_cond_dev"], hh)
    if d["B_mi_holdout"] is not None:
        tabs["B_mi_holdout"] = B.tab_B(d["B_mi_holdout"])
    useful = B.predictive_useful(d["D_wf"], d["D_hold"])
    if useful is not None:
        tabs["D_useful"] = B.tab_D(useful, d["D_wf"], d["D_hold"])
        tabs["D_info"] = B.tab_D_info(d["D_wf"])
        tabs["D_useful_rows"] = useful[useful["useful_wf"]][["asset", "timeframe", "target", "horizon", "comparison",
                                                             "delta_r2", "q_bh", "useful_hold"]]
    if d["D_hold"] is not None:
        tabs["D_info_holdout"] = B.tab_D_info(d["D_hold"])
    for part in ("dev", "valid", "holdout"):
        if d[f"E_{part}"] is not None:
            tabs[f"E_{part}"] = B.tab_E(d[f"E_{part}"])
    for key in ("dv", "h"):
        ft = B.tab_F(d[f"F_ep_{key}"], d[f"F_mi_{key}"], d[f"F_oos_{key}"], d[f"F_st_{key}"])
        for k, v in ft.items():
            tabs[f"F_{key}_{k}"] = v
    for k, v in tabs.items():
        if v is None:
            continue
        v.to_csv(out / f"{k}.csv")
        print(f"\n===== {k} =====")
        print(v.round(4).to_string() if hasattr(v, "round") else v)


if __name__ == "__main__":
    main()
