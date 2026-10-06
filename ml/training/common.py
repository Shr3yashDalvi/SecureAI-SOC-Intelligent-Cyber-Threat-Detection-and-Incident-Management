"""Shared artifact and evaluation helpers."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "ml" / "data" / "processed"
ARTIFACT_DIR = PROJECT_ROOT / "ml" / "artifacts"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def dataset_hash() -> str:
    digest = hashlib.sha256()
    for name in ("secureai_train.csv", "secureai_test.csv"):
        digest.update(file_sha256(DATA_DIR / name).encode("ascii"))
    return digest.hexdigest()


def created_at() -> str:
    return datetime.now(UTC).isoformat()


def save_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def normalize_anomaly_risk(
    raw_scores: np.ndarray | list[float],
    *,
    inverted_p01: float,
    inverted_p99: float,
) -> np.ndarray:
    """Map Isolation Forest decision scores to anomaly risk.

    sklearn decision_function is lower for more anomalous samples. We invert it,
    robust-min-max against training-normal percentiles, and clip to 0..100.
    """
    raw = np.asarray(raw_scores, dtype=float)
    inverted = -raw
    width = max(float(inverted_p99 - inverted_p01), 1e-12)
    return np.clip((inverted - inverted_p01) / width * 100.0, 0.0, 100.0)
