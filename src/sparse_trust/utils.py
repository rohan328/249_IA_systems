"""Deterministic IDs, validated serialization, hashing, and reproducibility manifests."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np


def stable_seed(*parts: object, seed: int = 249) -> int:
    """Unlike Python's hash(), this seed is stable between machines and processes."""
    payload = json.dumps([seed, *map(str, parts)], separators=(",", ":"))
    return int.from_bytes(hashlib.sha256(payload.encode()).digest()[:4], "little")


def sha256(path: str | Path) -> str:
    """Hash large checkpoints without loading them into memory."""
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def json_safe(value: Any) -> Any:
    """Convert scientific values and undefined metrics into valid portable JSON."""
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [json_safe(v) for v in value]
    if isinstance(value, (np.integer, np.bool_)):
        return value.item()
    if isinstance(value, (float, np.floating)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, Path):
        return str(value)
    return value


def write_json(path: str | Path, value: Any) -> None:
    """Atomically replace a JSON file; NaN and Infinity are never emitted."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(json_safe(value), indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def read_json(path: str | Path) -> Any:
    """Read a UTF-8 JSON file."""
    return json.loads(Path(path).read_text())


def read_ids(path: str | Path) -> list[str]:
    """Read frame identifiers as strings, preserving KITTI's leading zeroes."""
    ids = Path(path).read_text().split()
    if len(set(ids)) != len(ids):
        raise ValueError(f"Duplicate frame IDs in {path}")
    return ids


def manifest(**extra: Any) -> dict:
    """Capture actual installed versions and the UTC timestamp of an operation."""
    versions = {}
    for name in ["numpy", "pandas", "scipy", "scikit-learn", "matplotlib", "torch", "spconv-cu118", "numba"]:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = "not installed"
    return {"created_utc": datetime.now(timezone.utc).isoformat(),
            "python": platform.python_version(), "platform": platform.platform(),
            "packages": versions, **extra}


def git_commit(root: str | Path) -> str:
    """Require an identifiable upstream checkout rather than silently using unknown code."""
    return subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
