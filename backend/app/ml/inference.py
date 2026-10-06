"""Validated online inference against Phase 5 feature snapshots."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from app.ml.explanations import explain_attack_prediction
from app.ml.features import IF_FEATURES, RF_FEATURES
from app.ml.normalization import normalize_anomaly_risk
from app.ml.registry import ModelRegistry, get_model_registry
from app.ml.schemas import (
    IsolationForestResult,
    MLInferenceResult,
    RandomForestResult,
)


def _value(source: Any, name: str) -> float:
    value = source.get(name) if isinstance(source, dict) else getattr(source, name)
    if value is None:
        if name == "login_hour":
            return 0.0
        raise ValueError(f"Required ML feature is missing: {name}")
    number = float(value)
    if not np.isfinite(number):
        raise ValueError(f"Required ML feature is non-finite: {name}")
    return number


def extract_feature_values(source: Any, order: list[str]) -> list[float]:
    return [_value(source, name) for name in order]


def run_random_forest(
    features: Any,
    *,
    registry: ModelRegistry | None = None,
) -> RandomForestResult:
    service = registry or get_model_registry()
    if not service.random_forest_ready:
        return RandomForestResult(
            status="ML_MODEL_UNAVAILABLE",
            error=service.rf_error or "Random Forest artifact unavailable",
        )
    try:
        assert service.rf_bundle is not None
        model = service.rf_bundle["model"]
        values = extract_feature_values(features, RF_FEATURES)
        matrix = pd.DataFrame([values], columns=RF_FEATURES, dtype=float)
        probabilities = model.predict_proba(matrix)[0]
        attack_index = list(model.classes_).index(1)
        attack_probability = float(probabilities[attack_index])
        prediction_value = int(model.predict(matrix)[0])
        explanation = explain_attack_prediction(
            explainer=service.shap_explainer(),
            model=model,
            matrix=matrix.to_numpy(),
            feature_names=RF_FEATURES,
            feature_values=values,
        )
        return RandomForestResult(
            status="OK",
            prediction="ATTACK" if prediction_value == 1 else "NORMAL",
            attack_probability=attack_probability,
            ml_score=min(100.0, max(0.0, attack_probability * 100.0)),
            model_version=str(service.rf_bundle["model_version"]),
            explanation=explanation,
        )
    except Exception as exc:
        return RandomForestResult(
            status="ERROR",
            model_version=(
                str(service.rf_bundle.get("model_version"))
                if service.rf_bundle
                else None
            ),
            error=f"{type(exc).__name__}: {exc}",
        )


def run_isolation_forest(
    features: Any,
    *,
    registry: ModelRegistry | None = None,
) -> IsolationForestResult:
    service = registry or get_model_registry()
    if not service.isolation_forest_ready:
        return IsolationForestResult(
            status="ML_MODEL_UNAVAILABLE",
            error=service.if_error or "Isolation Forest artifact unavailable",
        )
    try:
        assert service.if_bundle is not None
        model = service.if_bundle["model"]
        values = extract_feature_values(features, IF_FEATURES)
        matrix = pd.DataFrame([values], columns=IF_FEATURES, dtype=float)
        raw = float(model.decision_function(matrix)[0])
        is_anomaly = bool(int(model.predict(matrix)[0]) == -1)
        norm = service.if_bundle["normalization"]
        risk = normalize_anomaly_risk(
            raw,
            inverted_p01=float(norm["inverted_p01"]),
            inverted_p99=float(norm["inverted_p99"]),
        )
        return IsolationForestResult(
            status="OK",
            is_anomaly=is_anomaly,
            raw_anomaly_score=raw,
            normalized_anomaly_risk=risk,
            model_version=str(service.if_bundle["model_version"]),
        )
    except Exception as exc:
        return IsolationForestResult(
            status="ERROR",
            model_version=(
                str(service.if_bundle.get("model_version"))
                if service.if_bundle
                else None
            ),
            error=f"{type(exc).__name__}: {exc}",
        )


def run_ml_inference(
    features: Any,
    *,
    registry: ModelRegistry | None = None,
) -> MLInferenceResult:
    service = registry or get_model_registry()
    return MLInferenceResult(
        random_forest=run_random_forest(features, registry=service),
        isolation_forest=run_isolation_forest(features, registry=service),
    )
