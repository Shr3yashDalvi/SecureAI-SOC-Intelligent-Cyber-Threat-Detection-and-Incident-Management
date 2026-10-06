"""Idempotent persistence of model versions and inference outputs."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.models import AnomalyResult, MLPrediction, ModelVersion
from app.ml.registry import ModelRegistry
from app.ml.schemas import MLInferenceResult


def _model_version(
    db: Session,
    *,
    name: str,
    model_type: str,
    artifact_path: str,
    metadata: dict,
) -> ModelVersion:
    row = db.query(ModelVersion).filter(ModelVersion.name == name).one_or_none()
    if row is None:
        row = ModelVersion(name=name, model_type=model_type)
        db.add(row)
    row.artifact_path = artifact_path
    row.is_active = True
    row.model_metadata = metadata
    db.flush()
    return row


def persist_inference(
    db: Session,
    *,
    event_id: int,
    inference: MLInferenceResult,
    registry: ModelRegistry,
) -> tuple[MLPrediction, AnomalyResult]:
    rf = inference.random_forest
    isolation = inference.isolation_forest
    rf_version = None
    if rf.model_version and registry.rf_metadata:
        rf_version = _model_version(
            db,
            name=rf.model_version,
            model_type="RANDOM_FOREST",
            artifact_path=str(registry.artifact_dir / "random_forest.joblib"),
            metadata=registry.rf_metadata,
        )
    if_version = None
    if isolation.model_version and registry.if_metadata:
        if_version = _model_version(
            db,
            name=isolation.model_version,
            model_type="ISOLATION_FOREST",
            artifact_path=str(registry.artifact_dir / "isolation_forest.joblib"),
            metadata=registry.if_metadata,
        )

    prediction = (
        db.query(MLPrediction).filter(MLPrediction.event_id == event_id).one_or_none()
    )
    if prediction is None:
        prediction = MLPrediction(event_id=event_id)
        db.add(prediction)
    prediction.model_version_id = rf_version.id if rf_version else None
    prediction.prediction = rf.prediction
    prediction.attack_probability = rf.attack_probability
    prediction.ml_score = rf.ml_score
    prediction.model_version = rf.model_version
    prediction.status = rf.status
    prediction.explanation = [factor.as_dict() for factor in rf.explanation]

    anomaly = (
        db.query(AnomalyResult).filter(AnomalyResult.event_id == event_id).one_or_none()
    )
    if anomaly is None:
        anomaly = AnomalyResult(event_id=event_id)
        db.add(anomaly)
    anomaly.model_version_id = if_version.id if if_version else None
    anomaly.is_anomaly = isolation.is_anomaly
    anomaly.raw_anomaly_score = isolation.raw_anomaly_score
    anomaly.normalized_anomaly_risk = isolation.normalized_anomaly_risk
    anomaly.model_version = isolation.model_version
    anomaly.status = isolation.status
    db.flush()
    return prediction, anomaly
