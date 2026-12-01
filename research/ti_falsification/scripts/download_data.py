#!/usr/bin/env python
"""Download, verify, clean and validate all Binance series. Idempotent (cached)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tifals.config import load_config, setup_logging  # noqa: E402
from tifals.data.binance import download_series  # noqa: E402
from tifals.data.store import clean_path  # noqa: E402
from tifals.data.validate import clean_series, cross_timeframe_check, save_quality  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=None)
    ap.add_argument("--no-rest", action="store_true")
    args = ap.parse_args()
    cfg = load_config(args.config)
    log = setup_logging(cfg, "download")
    reports, xchecks, cleaned = [], [], {}
    for sym in cfg["data"]["assets"]:
        for tf in cfg["data"]["timeframes"]:
            metas = download_series(cfg, sym, tf)
            df, q = clean_series(cfg, sym, tf, rest_check=not args.no_rest)
            q["archives"] = {"n": len(metas), "problems": [m for m in metas if m["status"] not in ("ok", "cached")]}
            df.to_parquet(clean_path(cfg, sym, tf), index=False)
            cleaned[(sym, tf)] = df
            reports.append(q)
            log.info("%s %s: %d bars %s -> %s, missing %.3f%%, gaps %d, outliers %d",
                     sym, tf, q["n_bars"], q["first_open"], q["last_open"], q["pct_missing"],
                     q["n_gaps"], q["n_return_outliers_flagged"])
        tfs = cfg["data"]["timeframes"]
        for coarse in tfs[1:]:
            xchecks.append({"symbol": sym} | cross_timeframe_check(cleaned[(sym, tfs[0])], cleaned[(sym, coarse)],
                                                                   tfs[0], coarse))
    save_quality(cfg, reports, xchecks)
    log.info("done")


if __name__ == "__main__":
    main()
