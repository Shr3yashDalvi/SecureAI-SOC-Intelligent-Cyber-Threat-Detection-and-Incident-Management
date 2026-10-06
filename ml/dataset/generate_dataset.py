"""Generate the deterministic SecureAI Application-Security Dataset.

Employee identities are split before row generation. The supervised dataset
contains known Version 1 scenarios only. LOW_AND_SLOW_EXFILTRATION is emitted
to a separate unseen benchmark and is never used to fit the Random Forest.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from ml.config.features import (
    ALL_FEATURES,
    DATASET_VERSION,
    KNOWN_SCENARIOS,
    LOW_AND_SLOW_SCENARIO,
    RANDOM_STATE,
)
from ml.dataset.split_dataset import split_employees

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "ml" / "data" / "processed"

EMPLOYEE_COUNT = 120
NORMAL_ROWS_PER_EMPLOYEE = 18
ATTACK_ROWS_PER_SCENARIO = 4


def _normal(rng: np.random.Generator) -> dict[str, float | int]:
    downloads_10 = int(rng.poisson(0.7))
    sensitive_10 = int(min(downloads_10, rng.binomial(downloads_10, 0.02)))
    downloads_8h = int(max(downloads_10, rng.poisson(7.5)))
    sensitive_8h = int(max(sensitive_10, rng.binomial(downloads_8h, 0.03)))
    return {
        "failed_logins_5_min": int(rng.poisson(0.15)),
        "failed_logins_30_min": int(rng.poisson(0.45)),
        "login_hour": int(rng.integers(9, 18)),
        "is_off_hours": 0,
        "is_known_device": 1,
        "is_new_location": 0,
        "downloads_10_min": downloads_10,
        "sensitive_downloads_10_min": sensitive_10,
        "admin_access_attempt": 0,
        "restricted_access_attempt": 0,
        "requests_5_min": int(downloads_10 + rng.poisson(3)),
        "bytes_transferred": float(
            sum(rng.integers(20_000, 2_000_000, size=downloads_10))
        ),
        "downloads_8h": downloads_8h,
        "sensitive_downloads_8h": sensitive_8h,
    }


def _attack(scenario: str, rng: np.random.Generator) -> dict[str, float | int]:
    row = _normal(rng)
    if scenario == "BRUTE_FORCE":
        row["failed_logins_5_min"] = int(rng.integers(11, 31))
        row["failed_logins_30_min"] = int(
            row["failed_logins_5_min"] + rng.integers(0, 30)
        )
        row["requests_5_min"] = int(row["failed_logins_5_min"] + rng.integers(1, 8))
    elif scenario == "SUSPICIOUS_LOGIN":
        row["login_hour"] = int(rng.choice([0, 1, 2, 3, 4, 22, 23]))
        row["is_off_hours"] = 1
        row["is_known_device"] = 0
        row["is_new_location"] = int(rng.integers(0, 2))
    elif scenario == "UNAUTHORIZED_ACCESS":
        row["admin_access_attempt"] = int(rng.integers(0, 2))
        row["restricted_access_attempt"] = 1 - int(row["admin_access_attempt"])
        row["requests_5_min"] = int(rng.integers(5, 35))
    elif scenario == "MASS_DOWNLOAD":
        count = int(rng.integers(100, 301))
        row["downloads_10_min"] = count
        row["sensitive_downloads_10_min"] = int(rng.integers(0, 30))
        row["requests_5_min"] = int(rng.integers(50, count + 20))
        row["bytes_transferred"] = float(count * rng.integers(100_000, 4_000_000))
        row["downloads_8h"] = int(count + rng.integers(0, 40))
        row["sensitive_downloads_8h"] = int(row["sensitive_downloads_10_min"])
    elif scenario == "POSSIBLE_DATA_EXFILTRATION":
        count = int(rng.integers(120, 501))
        sensitive = int(rng.integers(50, count + 1))
        row["downloads_10_min"] = count
        row["sensitive_downloads_10_min"] = sensitive
        row["requests_5_min"] = int(rng.integers(60, count + 30))
        row["bytes_transferred"] = float(count * rng.integers(500_000, 8_000_000))
        row["downloads_8h"] = int(count + rng.integers(0, 80))
        row["sensitive_downloads_8h"] = sensitive
    elif scenario == "POSSIBLE_ACCOUNT_TAKEOVER":
        failed = int(rng.integers(12, 31))
        count = int(rng.integers(100, 651))
        sensitive = int(rng.integers(50, count + 1))
        row.update(
            {
                "failed_logins_5_min": failed,
                "failed_logins_30_min": int(failed + rng.integers(0, 25)),
                "login_hour": int(rng.integers(0, 5)),
                "is_off_hours": 1,
                "is_known_device": 0,
                "is_new_location": 1,
                "downloads_10_min": count,
                "sensitive_downloads_10_min": sensitive,
                "admin_access_attempt": 1,
                "restricted_access_attempt": int(rng.integers(0, 2)),
                "requests_5_min": int(rng.integers(80, count + failed + 20)),
                "bytes_transferred": float(
                    count * rng.integers(500_000, 8_000_000)
                ),
                "downloads_8h": int(count + rng.integers(0, 100)),
                "sensitive_downloads_8h": sensitive,
            }
        )
    else:
        raise ValueError(f"Unsupported scenario: {scenario}")
    return row


def _rows_for_employee(
    employee_id: str,
    split: str,
    *,
    seed: int,
) -> list[dict[str, object]]:
    rng = np.random.default_rng(seed)
    base_time = datetime(2026, 1, 1, 9, 0, tzinfo=UTC) + timedelta(
        days=int(employee_id.split("-")[-1])
    )
    rows: list[dict[str, object]] = []
    row_index = 0
    for _ in range(NORMAL_ROWS_PER_EMPLOYEE):
        rows.append(
            {
                "employee_id": employee_id,
                "snapshot_time": (base_time + timedelta(minutes=10 * row_index)).isoformat(),
                **_normal(rng),
                "label": 0,
                "scenario_type": "NORMAL",
                "split": split,
            }
        )
        row_index += 1
    for scenario in KNOWN_SCENARIOS:
        if scenario == "NORMAL":
            continue
        for _ in range(ATTACK_ROWS_PER_SCENARIO):
            rows.append(
                {
                    "employee_id": employee_id,
                    "snapshot_time": (
                        base_time + timedelta(minutes=10 * row_index)
                    ).isoformat(),
                    **_attack(scenario, rng),
                    "label": 1,
                    "scenario_type": scenario,
                    "split": split,
                }
            )
            row_index += 1
    return rows


def _low_and_slow_rows(test_employees: list[str]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for index, employee_id in enumerate(test_employees):
        rng = np.random.default_rng(RANDOM_STATE + 10_000 + index)
        total = int(rng.integers(120, 161))
        max_10 = int(rng.integers(3, 7))
        sensitive = int(rng.integers(12, min(45, total) + 1))
        row = _normal(rng)
        row.update(
            {
                "downloads_10_min": max_10,
                "sensitive_downloads_10_min": int(rng.integers(0, 3)),
                "requests_5_min": int(rng.integers(3, 12)),
                "bytes_transferred": float(
                    max_10 * rng.integers(100_000, 2_000_000)
                ),
                "downloads_8h": total,
                "sensitive_downloads_8h": sensitive,
            }
        )
        rows.append(
            {
                "employee_id": employee_id,
                "snapshot_time": datetime(
                    2026, 6, 1 + (index % 20), 16, 55, tzinfo=UTC
                ).isoformat(),
                **row,
                "label": 1,
                "scenario_type": LOW_AND_SLOW_SCENARIO,
                "split": "benchmark",
            }
        )
    return pd.DataFrame(rows)


def generate(output_dir: Path = OUTPUT_DIR) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    employees = [f"EMP-{number:04d}" for number in range(1, EMPLOYEE_COUNT + 1)]
    train_employees, test_employees = split_employees(employees)

    train_rows: list[dict[str, object]] = []
    test_rows: list[dict[str, object]] = []
    for index, employee_id in enumerate(train_employees):
        train_rows.extend(
            _rows_for_employee(
                employee_id,
                "train",
                seed=RANDOM_STATE + index,
            )
        )
    for index, employee_id in enumerate(test_employees):
        test_rows.extend(
            _rows_for_employee(
                employee_id,
                "test",
                seed=RANDOM_STATE + 5_000 + index,
            )
        )

    ordered = [
        "employee_id",
        "snapshot_time",
        *ALL_FEATURES,
        "label",
        "scenario_type",
        "split",
    ]
    train = pd.DataFrame(train_rows)[ordered]
    test = pd.DataFrame(test_rows)[ordered]
    benchmark = _low_and_slow_rows(test_employees)[ordered]

    train.to_csv(output_dir / "secureai_train.csv", index=False)
    test.to_csv(output_dir / "secureai_test.csv", index=False)
    benchmark.to_csv(output_dir / "secureai_low_and_slow.csv", index=False)
    split_manifest = {
        "dataset_version": DATASET_VERSION,
        "random_state": RANDOM_STATE,
        "train_employees": train_employees,
        "test_employees": test_employees,
        "employee_overlap": sorted(set(train_employees) & set(test_employees)),
    }
    (output_dir / "employee_split.json").write_text(
        json.dumps(split_manifest, indent=2),
        encoding="utf-8",
    )
    return {
        "train_rows": len(train),
        "test_rows": len(test),
        "benchmark_rows": len(benchmark),
        "train_employees": len(train_employees),
        "test_employees": len(test_employees),
        "employee_overlap": 0,
    }


if __name__ == "__main__":
    print(json.dumps(generate(), indent=2))
