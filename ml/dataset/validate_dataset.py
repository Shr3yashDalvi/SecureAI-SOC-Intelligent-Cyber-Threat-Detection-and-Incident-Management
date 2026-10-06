"""Validate SecureAI dataset contracts and leakage protections."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from ml.config.features import (
    ALL_FEATURES,
    BINARY_FEATURES,
    COUNT_FEATURES,
    IF_FEATURES,
    KNOWN_SCENARIOS,
    RF_FEATURES,
    TARGET_LEAKAGE_COLUMNS,
)
from ml.dataset.generate_dataset import OUTPUT_DIR


def _validate_frame(frame: pd.DataFrame, *, expected_split: str) -> list[str]:
    errors: list[str] = []
    required = {
        "employee_id",
        "snapshot_time",
        *ALL_FEATURES,
        "label",
        "scenario_type",
        "split",
    }
    missing = sorted(required - set(frame.columns))
    if missing:
        errors.append(f"missing columns: {missing}")
        return errors
    if frame[list(required)].isna().any().any():
        errors.append("required columns contain missing values")
    if not set(frame["label"].unique()).issubset({0, 1}):
        errors.append("labels must be 0 or 1")
    if not set(frame["scenario_type"].unique()).issubset(set(KNOWN_SCENARIOS)):
        errors.append("unknown scenario in supervised data")
    if set(frame["split"].unique()) != {expected_split}:
        errors.append(f"unexpected split values for {expected_split}")
    for name in BINARY_FEATURES:
        if not set(frame[name].unique()).issubset({0, 1}):
            errors.append(f"{name} must contain only 0/1")
    if (frame[COUNT_FEATURES] < 0).any().any():
        errors.append("count features cannot be negative")
    if (frame["bytes_transferred"] < 0).any():
        errors.append("bytes_transferred cannot be negative")
    if not frame["login_hour"].between(0, 23).all():
        errors.append("login_hour must be in 0..23")
    if (frame["sensitive_downloads_10_min"] > frame["downloads_10_min"]).any():
        errors.append("sensitive 10-minute downloads exceed total downloads")
    if (frame["sensitive_downloads_8h"] > frame["downloads_8h"]).any():
        errors.append("sensitive 8-hour downloads exceed total downloads")
    try:
        pd.to_datetime(frame["snapshot_time"], utc=True)
    except (TypeError, ValueError):
        errors.append("snapshot_time is not valid timezone-aware datetime data")
    return errors


def validate_dataset(data_dir: Path = OUTPUT_DIR) -> dict[str, Any]:
    train = pd.read_csv(data_dir / "secureai_train.csv")
    test = pd.read_csv(data_dir / "secureai_test.csv")
    benchmark = pd.read_csv(data_dir / "secureai_low_and_slow.csv")
    split = json.loads((data_dir / "employee_split.json").read_text(encoding="utf-8"))

    errors = [
        *_validate_frame(train, expected_split="train"),
        *_validate_frame(test, expected_split="test"),
    ]
    train_employees = set(train["employee_id"])
    test_employees = set(test["employee_id"])
    overlap = sorted(train_employees & test_employees)
    if overlap:
        errors.append(f"employee leakage: {overlap}")
    if split.get("employee_overlap"):
        errors.append("split manifest reports employee overlap")
    if TARGET_LEAKAGE_COLUMNS & set(RF_FEATURES):
        errors.append("RF feature contract contains target leakage")
    if TARGET_LEAKAGE_COLUMNS & set(IF_FEATURES):
        errors.append("IF feature contract contains target leakage")
    if set(benchmark["employee_id"]) - test_employees:
        errors.append("benchmark contains identities outside held-out employees")
    if (benchmark["downloads_10_min"] >= 100).any():
        errors.append("low-and-slow benchmark crosses MASS_DOWNLOAD threshold")

    duplicate_rows = {
        "train_exact": int(train.duplicated().sum()),
        "test_exact": int(test.duplicated().sum()),
    }
    result: dict[str, Any] = {
        "valid": not errors,
        "errors": errors,
        "train_rows": len(train),
        "test_rows": len(test),
        "benchmark_rows": len(benchmark),
        "train_employees": len(train_employees),
        "test_employees": len(test_employees),
        "employee_overlap": len(overlap),
        "feature_count": len(ALL_FEATURES),
        "rf_feature_count": len(RF_FEATURES),
        "if_feature_count": len(IF_FEATURES),
        "train_class_distribution": {
            str(key): int(value)
            for key, value in Counter(train["label"]).items()
        },
        "test_class_distribution": {
            str(key): int(value)
            for key, value in Counter(test["label"]).items()
        },
        "train_scenario_distribution": {
            str(key): int(value)
            for key, value in Counter(train["scenario_type"]).items()
        },
        "duplicates_examined": duplicate_rows,
        "target_leakage_check": not (
            TARGET_LEAKAGE_COLUMNS & set(RF_FEATURES)
            or TARGET_LEAKAGE_COLUMNS & set(IF_FEATURES)
        ),
    }
    if errors:
        raise ValueError(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    print(json.dumps(validate_dataset(), indent=2))
