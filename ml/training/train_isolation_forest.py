"""Train Isolation Forest on normal training employees only."""

from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import IsolationForest

from ml.config.features import (
    DATASET_VERSION,
    IF_FEATURES,
    IF_MODEL_VERSION,
    RANDOM_STATE,
)
from ml.dataset.validate_dataset import validate_dataset
from ml.training.common import (
    ARTIFACT_DIR,
    DATA_DIR,
    created_at,
    dataset_hash,
    normalize_anomaly_risk,
    save_json,
)


def train() -> dict[str, object]:
    validation = validate_dataset()
    train_frame = pd.read_csv(DATA_DIR / "secureai_train.csv")
    test_frame = pd.read_csv(DATA_DIR / "secureai_test.csv")
    normal_train = train_frame[train_frame["label"] == 0].copy()

    model = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    model.fit(normal_train[IF_FEATURES])

    normal_raw = model.decision_function(normal_train[IF_FEATURES])
    inverted = -normal_raw
    inverted_p01 = float(np.percentile(inverted, 1))
    inverted_p99 = float(np.percentile(inverted, 99))
    test_raw = model.decision_function(test_frame[IF_FEATURES])
    test_risk = normalize_anomaly_risk(
        test_raw,
        inverted_p01=inverted_p01,
        inverted_p99=inverted_p99,
    )

    normalization = {
        "method": "robust_minmax_inverted_decision_function",
        "inverted_p01": inverted_p01,
        "inverted_p99": inverted_p99,
        "clip_min": 0.0,
        "clip_max": 100.0,
        "fitted_on": "normal_training_rows_only",
    }
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_order": IF_FEATURES,
            "model_version": IF_MODEL_VERSION,
            "dataset_version": DATASET_VERSION,
            "normalization": normalization,
        },
        ARTIFACT_DIR / "isolation_forest.joblib",
    )
    metadata: dict[str, object] = {
        "model_type": "IsolationForest",
        "model_version": IF_MODEL_VERSION,
        "created_at": created_at(),
        "feature_order": IF_FEATURES,
        "training_row_count": int(len(normal_train)),
        "training_employee_count": int(normal_train["employee_id"].nunique()),
        "training_data": "NORMAL ONLY",
        "random_state": RANDOM_STATE,
        "scikit_learn_version": sklearn.__version__,
        "hyperparameters": {
            "n_estimators": 200,
            "contamination": 0.05,
            "n_jobs": -1,
        },
        "normalization": normalization,
        "evaluation_summary": {
            "test_risk_min": float(test_risk.min()),
            "test_risk_max": float(test_risk.max()),
            "normal_test_mean_risk": float(test_risk[test_frame["label"] == 0].mean()),
            "attack_test_mean_risk": float(test_risk[test_frame["label"] == 1].mean()),
            "test_anomaly_count": int((model.predict(test_frame[IF_FEATURES]) == -1).sum()),
        },
        "dataset_version": DATASET_VERSION,
        "dataset_sha256": dataset_hash(),
        "employee_overlap": validation["employee_overlap"],
    }
    save_json(ARTIFACT_DIR / "if_metadata.json", metadata)
    return metadata


if __name__ == "__main__":
    print(json.dumps(train(), indent=2))
