"""Evaluate individual and combined SecureAI detection signals."""

from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from ml.config.features import IF_FEATURES, RF_FEATURES
from ml.training.common import (
    ARTIFACT_DIR,
    DATA_DIR,
    normalize_anomaly_risk,
    save_json,
)


def _binary_metrics(y_true: pd.Series, predicted: np.ndarray) -> dict[str, object]:
    matrix = confusion_matrix(y_true, predicted, labels=[0, 1])
    tn, fp, fn, tp = matrix.ravel()
    return {
        "accuracy": float(accuracy_score(y_true, predicted)),
        "precision": float(precision_score(y_true, predicted, zero_division=0)),
        "recall": float(recall_score(y_true, predicted, zero_division=0)),
        "f1": float(f1_score(y_true, predicted, zero_division=0)),
        "false_positive_rate": float(fp / (fp + tn)) if fp + tn else 0.0,
        "false_negative_rate": float(fn / (fn + tp)) if fn + tp else 0.0,
        "confusion_matrix": matrix.tolist(),
    }


def _rule_score(frame: pd.DataFrame) -> np.ndarray:
    brute = frame["failed_logins_5_min"].to_numpy() > 10
    suspicious_count = (
        frame["is_off_hours"].to_numpy()
        + (1 - frame["is_known_device"].to_numpy())
        + frame["is_new_location"].to_numpy()
    )
    suspicious = suspicious_count >= 2
    unauthorized = (
        frame["admin_access_attempt"].to_numpy()
        + frame["restricted_access_attempt"].to_numpy()
    ) > 0
    mass = frame["downloads_10_min"].to_numpy() >= 100
    exfil = mass & (frame["sensitive_downloads_10_min"].to_numpy() >= 50)
    ato = brute & suspicious & (unauthorized | mass | exfil)
    score = (
        brute * 40
        + suspicious * np.minimum(
            40,
            frame["is_off_hours"].to_numpy() * 10
            + (1 - frame["is_known_device"].to_numpy()) * 15
            + frame["is_new_location"].to_numpy() * 15,
        )
        + unauthorized * 30
        + mass * 30
        + exfil * 25
        + ato * 50
    )
    return np.clip(score, 0, 100).astype(float)


def _behaviour_score(frame: pd.DataFrame) -> np.ndarray:
    score = (
        frame["is_off_hours"].to_numpy() * 20
        + (1 - frame["is_known_device"].to_numpy()) * 25
        + frame["is_new_location"].to_numpy() * 25
    ).astype(float)
    d10 = frame["downloads_10_min"].to_numpy()
    d8 = frame["downloads_8h"].to_numpy()
    s10 = frame["sensitive_downloads_10_min"].to_numpy()
    req = frame["requests_5_min"].to_numpy()
    score += np.where(d10 > 1.111, np.minimum(30, 10 + d10 / 50), np.where(d10 > 0.278, 10, 0))
    score += np.where(d8 > 40, np.minimum(35, 15 + d8 / 10), np.where(d8 > 16, 12, 0))
    score += np.where(s10 > 0, np.minimum(20, 5 + s10 / 40), 0)
    score += np.where(req >= 50, 8, 0)
    return np.clip(score, 0, 100)


def evaluate() -> dict[str, object]:
    test = pd.read_csv(DATA_DIR / "secureai_test.csv")
    benchmark = pd.read_csv(DATA_DIR / "secureai_low_and_slow.csv")
    rf_bundle = joblib.load(ARTIFACT_DIR / "random_forest.joblib")
    if_bundle = joblib.load(ARTIFACT_DIR / "isolation_forest.joblib")
    rf = rf_bundle["model"]
    isolation = if_bundle["model"]
    norm = if_bundle["normalization"]

    ml_score = rf.predict_proba(test[RF_FEATURES])[:, 1] * 100.0
    raw = isolation.decision_function(test[IF_FEATURES])
    anomaly = normalize_anomaly_risk(
        raw,
        inverted_p01=norm["inverted_p01"],
        inverted_p99=norm["inverted_p99"],
    )
    rules = _rule_score(test)
    behaviour = _behaviour_score(test)
    full_risk = 0.35 * ml_score + 0.25 * anomaly + 0.25 * rules + 0.15 * behaviour

    predictions = {
        "rules_only": (rules > 0).astype(int),
        "random_forest_only": (ml_score >= 50).astype(int),
        "isolation_forest_only": (anomaly >= 50).astype(int),
        "rules_plus_behaviour": ((0.625 * rules + 0.375 * behaviour) >= 51).astype(int),
        "rf_plus_if": ((0.583333 * ml_score + 0.416667 * anomaly) >= 51).astype(int),
        "full_secureai_soc": (full_risk >= 51).astype(int),
    }
    comparison = {
        name: _binary_metrics(test["label"], values)
        for name, values in predictions.items()
    }

    low_ml = rf.predict_proba(benchmark[RF_FEATURES])[:, 1] * 100.0
    low_raw = isolation.decision_function(benchmark[IF_FEATURES])
    low_anomaly = normalize_anomaly_risk(
        low_raw,
        inverted_p01=norm["inverted_p01"],
        inverted_p99=norm["inverted_p99"],
    )
    low_rules = _rule_score(benchmark)
    low_behaviour = _behaviour_score(benchmark)
    low_full = (
        0.35 * low_ml
        + 0.25 * low_anomaly
        + 0.25 * low_rules
        + 0.15 * low_behaviour
    )
    payload: dict[str, object] = {
        "held_out_rows": int(len(test)),
        "class_counts": {
            str(key): int(value)
            for key, value in test["label"].value_counts().sort_index().items()
        },
        "model_comparison": comparison,
        "low_and_slow_benchmark": {
            "rows": int(len(benchmark)),
            "total_downloads_min": int(benchmark["downloads_8h"].min()),
            "total_downloads_max": int(benchmark["downloads_8h"].max()),
            "max_downloads_10_min": int(benchmark["downloads_10_min"].max()),
            "mass_download_trigger_count": int(
                (benchmark["downloads_10_min"] >= 100).sum()
            ),
            "ml_score_mean": float(low_ml.mean()),
            "ml_score_min": float(low_ml.min()),
            "ml_score_max": float(low_ml.max()),
            "anomaly_risk_mean": float(low_anomaly.mean()),
            "anomaly_risk_min": float(low_anomaly.min()),
            "anomaly_risk_max": float(low_anomaly.max()),
            "behaviour_score_mean": float(low_behaviour.mean()),
            "full_risk_mean": float(low_full.mean()),
            "full_risk_min": float(low_full.min()),
            "full_risk_max": float(low_full.max()),
        },
    }
    save_json(ARTIFACT_DIR / "evaluation.json", payload)
    return payload


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
