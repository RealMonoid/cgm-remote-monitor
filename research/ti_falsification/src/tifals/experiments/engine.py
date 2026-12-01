"""Parallel Monte-Carlo engine with checkpoints.

A *job* = (symbol, timeframe, part, model, n_sim). Its surrogates are split into chunks that are
executed in worker processes; every finished chunk is written to disk immediately, so an
interrupted run resumes where it stopped. Seeds are derived from (master seed, labels, sim index),
hence results do not depend on scheduling or the number of workers.
"""
from __future__ import annotations

import logging
import os
import pickle
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from ..config import Config, seeds_for
from ..data.store import get_part, ohlc_arrays
from ..indicators.core import indicator_params
from ..indicators.stats_vector import compute_stats
from ..nulls.models import Calibration, block_bootstrap_real, garch_filter, generate

log = logging.getLogger("tifals.engine")

_CAL_CACHE: dict = {}


def calib_path(cfg: Config, sym: str, tf: str) -> Path:
    return cfg.path("checkpoints") / "calibration" / f"{sym}_{tf}.pkl"


def get_calibration(cfg: Config, sym: str, tf: str) -> Calibration:
    """Calibrate all null models on the development (training) segment; cached on disk."""
    p = calib_path(cfg, sym, tf)
    if p.exists():
        with open(p, "rb") as fh:
            return pickle.load(fh)
    df = get_part(cfg, sym, tf, "dev")
    o, h, l, c = ohlc_arrays(df)
    nc = cfg["nulls"]
    cal = Calibration.from_ohlc(o, h, l, c, shape_span=nc["ohlc_vol_span"], zbins=nc["ohlc_zbins"], fit=True)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "wb") as fh:
        pickle.dump(cal, fh)
    return cal


def start_conditions(cfg: Config, sym: str, tf: str, part: str, cal: Calibration) -> dict:
    """Starting close and starting conditional variances for a segment.
    dev: first real close and the fitted initial variance.
    other parts: first real close of the segment; variance filtered with the DEV parameters
    through all returns BEFORE the segment start (no information from the segment itself)."""
    if part == "dev":
        return {"c0": cal.c0, "h0_M3": cal.garch["h0"], "h0_M4": cal.gjr["h0"]}
    seg = get_part(cfg, sym, tf, part)
    full = get_part(cfg, sym, tf, "all" if part == "holdout" else "pre_holdout")
    before = full[full["time"] < seg["time"].iloc[0]]
    r = np.diff(np.log(before["close"].to_numpy()))
    out = {"c0": float(seg["close"].iloc[0])}
    for key, p in (("h0_M3", cal.garch), ("h0_M4", cal.gjr)):
        out[key] = float(garch_filter(r, p["mu"], p["omega"], p["alpha"], p["gamma"], p["beta"], p["h0"])[-1])
    return out


def _worker_chunk(task: dict):
    cfg_raw = task["cfg"]
    key = (task["sym"], task["tf"])
    if key not in _CAL_CACHE:
        with open(task["calib_path"], "rb") as fh:
            _CAL_CACHE[key] = pickle.load(fh)
    cal = _CAL_CACHE[key]
    p = task["ind_params"]
    ev = cfg_raw["events"]
    vals, hists, extra = [], [], []
    for seed in task["seeds"]:
        rng = np.random.default_rng(int(seed))
        model = task["model"]
        if model == "BOOT":
            o, h, l, c = block_bootstrap_real(*task["real_ohlc"], rng, task["boot_block"])
            info = {}
        else:
            h0 = task["start"].get(f"h0_{model}")
            o, h, l, c, info = generate(model, cal, task["n_bars"], rng, c0=task["start"]["c0"], h0=h0,
                                        iaaft_max_iter=cfg_raw["nulls"]["iaaft_max_iter"])
        if task.get("kind", "A") == "E":
            from .exp_e import evaluate_rules, metrics_vector
            res = evaluate_rules(o, h, l, c, p, task["tf"], cfg_raw["economic"]["cost_scenarios"], p["warmup"],
                                 cost_mult=task.get("cost_mult", 1.0))
            v, hs = metrics_vector(res), np.zeros((0,), np.int32)
        else:
            v, hs = compute_stats(o, h, l, c, p, ev)
        vals.append(v)
        hists.append(hs.astype(np.int32))
        extra.append(info.get("iaaft_iter", -1))
    return task["chunk_start"], np.array(vals), np.array(hists), np.array(extra)


def job_path(cfg: Config, exp: str, sym: str, tf: str, part: str, model: str) -> Path:
    return cfg.path("checkpoints") / exp / f"{sym}_{tf}_{part}_{model}.npz"


def run_jobs(cfg: Config, exp: str, jobs: list[dict], n_workers: int | None = None, chunk: int = 25,
             kind: str = "A") -> None:
    """jobs: dicts with sym, tf, part, model, n_sim. Skips jobs whose final checkpoint exists."""
    n_workers = n_workers or max(1, (os.cpu_count() or 2))
    p = indicator_params(cfg)
    tasks, pending = [], {}
    for j in jobs:
        out = job_path(cfg, exp, j["sym"], j["tf"], j["part"], j["model"])
        if out.exists():
            continue
        cal = get_calibration(cfg, j["sym"], j["tf"])
        seg = get_part(cfg, j["sym"], j["tf"], j["part"])
        n_bars = len(seg)
        start = start_conditions(cfg, j["sym"], j["tf"], j["part"], cal)
        seeds = seeds_for(cfg.seed, j["n_sim"], exp, j["sym"], j["tf"], j["part"], j["model"])
        chunk_dir = out.parent / "chunks" / out.stem
        chunk_dir.mkdir(parents=True, exist_ok=True)
        real = None
        boot_block = None
        if j["model"] == "BOOT":
            real = ohlc_arrays(seg)
            boot_block = int(max(100, cfg["nulls"]["boot_block_frac"] * n_bars))
        pending[out] = {"job": j, "chunk_dir": chunk_dir, "n_bars": n_bars, "start": start, "boot_block": boot_block}
        for s in range(0, j["n_sim"], chunk):
            cp = chunk_dir / f"{s:06d}.npz"
            if cp.exists():
                continue
            tasks.append({"cfg": cfg.raw, "sym": j["sym"], "tf": j["tf"], "model": j["model"],
                          "calib_path": str(calib_path(cfg, j["sym"], j["tf"])), "ind_params": p,
                          "seeds": seeds[s:s + chunk], "chunk_start": s, "n_bars": n_bars, "start": start,
                          "real_ohlc": real, "boot_block": boot_block, "chunk_path": str(cp), "kind": kind,
                          "cost_mult": cfg["economic"]["sol_spread_mult"] if j["sym"].startswith("SOL") else 1.0})
    # big series first for better load balancing
    tasks.sort(key=lambda t: -t["n_bars"] * (8 if t["model"] == "M5" else 1))
    t0 = time.time()
    log.info("%s: %d jobs pending, %d chunks to run on %d workers", exp, len(pending), len(tasks), n_workers)
    if tasks:
        with ProcessPoolExecutor(max_workers=n_workers) as ex:
            futs = {ex.submit(_worker_chunk, t): t for t in tasks}
            done = 0
            for f in as_completed(futs):
                t = futs[f]
                s, v, hs, extra = f.result()
                np.savez_compressed(t["chunk_path"], vals=v, hists=hs, extra=extra)
                done += 1
                if done % 50 == 0 or done == len(tasks):
                    log.info("%s: %d/%d chunks (%.0fs)", exp, done, len(tasks), time.time() - t0)
    # merge chunks
    for out, meta in pending.items():
        files = sorted(meta["chunk_dir"].glob("*.npz"))
        V, H, X = [], [], []
        for fp in files:
            z = np.load(fp)
            V.append(z["vals"])
            H.append(z["hists"])
            X.append(z["extra"])
        V, H, X = np.concatenate(V), np.concatenate(H), np.concatenate(X)
        assert V.shape[0] == meta["job"]["n_sim"], (out, V.shape)
        np.savez_compressed(out, vals=V, hists=H, extra=X, n_bars=meta["n_bars"],
                            start=np.array([meta["start"]["c0"], meta["start"].get("h0_M3", np.nan),
                                            meta["start"].get("h0_M4", np.nan)]))
        for fp in files:
            fp.unlink()
        meta["chunk_dir"].rmdir()


def real_stats(cfg: Config, sym: str, tf: str, part: str):
    seg = get_part(cfg, sym, tf, part)
    return compute_stats(*ohlc_arrays(seg), indicator_params(cfg), cfg["events"])
