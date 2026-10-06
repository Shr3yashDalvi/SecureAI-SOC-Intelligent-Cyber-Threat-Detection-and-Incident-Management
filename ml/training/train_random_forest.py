"""Train and evaluate the SecureAI Random Forest classifier."""

from __future__ import annotations

import json

import joblib
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from ml.config.features import (
    DATASET_VERSION,
    RANDOM_STATE,
    RF_FEATURES,
    RF_MODEL_VERSION,
)
from ml.dataset.validate_dataset import validate_dataset
from ml.training.common import (
    ARTIFACT_DIR,
    DATA_DIR,
    created_at,
    dataset_hash,
    save_json,
)


def _metrics(y_true: pd.Series, y_pred: list[int]) -> dict[str, object]:
    matrix = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = matrix.ravel()
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "false_positive_rate": float(fp / (fp + tn)) if fp + tn else 0.0,
        "false_negative_rate": float(fn / (fn + tp)) if fn + tp else 0.0,
        "confusion_matrix": matrix.tolist(),
    }


def train() -> dict[str, object]:
    validation = validate_dataset()
    train_frame = pd.read_csv(DATA_DIR / "secureai_train.csv")
    test_frame = pd.read_csv(DATA_DIR / "secureai_test.csv")

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=RANDOM_STATE,
        class_weight="balanced",
        n_jobs=-1,
    )
    model.fit(train_frame[RF_FEATURES], train_frame["label"])
    prediction = model.predict(test_frame[RF_FEATURES])
    probabilities = model.predict_proba(test_frame[RF_FEATURES])[:, 1]
    metrics = _metrics(test_frame["label"], prediction.tolist())
    metrics["ml_score_min"] = float(probabilities.min() * 100.0)
    metrics["ml_score_max"] = float(probabilities.max() * 100.0)

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "feature_order": RF_FEATURES,
            "model_version": RF_MODEL_VERSION,
            "dataset_version": DATASET_VERSION,
        },
        ARTIFACT_DIR / "random_forest.joblib",
    )
    metadata: dict[str, object] = {
        "model_type": "RandomForestClassifier",
        "model_version": RF_MODEL_VERSION,
        "created_at": created_at(),
        "feature_order": RF_FEATURES,
        "training_row_count": int(len(train_frame)),
        "training_employee_count": int(train_frame["employee_id"].nunique()),
        "test_row_count": int(len(test_frame)),
        "test_employee_count": int(test_frame["employee_id"].nunique()),
        "employee_overlap": validation["employee_overlap"],
        "random_state": RANDOM_STATE,
        "scikit_learn_version": sklearn.__version__,
        "hyperparameters": {
            "n_estimators": 200,
            "class_weight": "balanced",
            "n_jobs": -1,
        },
        "classes": {"0": "NORMAL", "1": "ATTACK"},
        "evaluation_metrics": metrics,
        "dataset_version": DATASET_VERSION,
        "dataset_sha256": dataset_hash(),
    }
    save_json(ARTIFACT_DIR / "rf_metadata.json", metadata)
    return metadata


if __name__ == "__main__":
    print(json.dumps(train(), indent=2))
