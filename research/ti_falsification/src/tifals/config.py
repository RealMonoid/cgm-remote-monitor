"""Configuration loading, path handling, logging and reproducible seeding."""
from __future__ import annotations

import copy
import hashlib
import json
import logging
import os
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _deep_update(base: dict, upd: dict) -> dict:
    for k, v in upd.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _deep_update(base[k], v)
        else:
            base[k] = v
    return base


@dataclass
class Config:
    raw: dict

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.raw.get(key, default)

    def path(self, key: str) -> Path:
        p = PROJECT_ROOT / self.raw["paths"][key]
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def seed(self) -> int:
        return int(self.raw["project"]["seed"])

    def hash(self) -> str:
        blob = json.dumps(self.raw, sort_keys=True, default=str).encode()
        return hashlib.sha256(blob).hexdigest()


def load_config(path: str | os.PathLike | None = None, overrides: list[str] | None = None) -> Config:
    """Load default.yaml, optionally merge another YAML (e.g. smoke.yaml) on top."""
    with open(PROJECT_ROOT / "config" / "default.yaml") as fh:
        cfg = yaml.safe_load(fh)
    if path is not None and Path(path).name != "default.yaml":
        with open(path) as fh:
            _deep_update(cfg, yaml.safe_load(fh) or {})
    for ov in overrides or []:
        key, val = ov.split("=", 1)
        node = cfg
        parts = key.split(".")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = yaml.safe_load(val)
    return Config(copy.deepcopy(cfg))


def stable_key(*parts: Any) -> int:
    """Stable 32-bit integer from arbitrary labels (independent of PYTHONHASHSEED)."""
    return zlib.crc32("|".join(map(str, parts)).encode())


def rng_for(master_seed: int, *labels: Any) -> np.random.Generator:
    """Independent, reproducible generator for a labelled task (order-independent under parallelism)."""
    ss = np.random.SeedSequence(entropy=master_seed, spawn_key=tuple(stable_key(l) for l in labels))
    return np.random.default_rng(ss)


def seeds_for(master_seed: int, n: int, *labels: Any) -> np.ndarray:
    """n independent 64-bit seeds for simulation index 0..n-1 of a labelled task."""
    ss = np.random.SeedSequence(entropy=master_seed, spawn_key=tuple(stable_key(l) for l in labels))
    return ss.generate_state(n, dtype=np.uint64)


def setup_logging(cfg: Config | None = None, name: str = "tifals", level: int = logging.INFO) -> logging.Logger:
    log_dir = (cfg.path("results") if cfg else PROJECT_ROOT / "results") / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("tifals")
    if not logger.handlers:
        logger.setLevel(level)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        sh = logging.StreamHandler()
        sh.setFormatter(fmt)
        fh = logging.FileHandler(log_dir / f"{name}.log")
        fh.setFormatter(fmt)
        logger.addHandler(sh)
        logger.addHandler(fh)
    return logger


TF_MS = {"1m": 60_000, "5m": 300_000, "15m": 900_000, "1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
TF_PER_YEAR = {k: 365.25 * 86_400_000 / v for k, v in TF_MS.items()}
