from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, require_any_role
from app.core.exceptions import not_found
from app.database.models import AnomalyResult, MLPrediction, ModelVersion
from app.database.session import get_db
from app.ml.registry import get_model_registry

router = APIRouter(prefix="/ml", tags=["ml"])
ml_reader = require_any_role("ADMIN", "SECURITY_ANALYST", "AUDITOR")


@router.get("/status")
def ml_status(_auth: AuthContext = Depends(ml_reader)) -> dict:
    return get_model_registry().status()


@router.get("/models")
def list_models(
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(ml_reader),
) -> list[dict]:
    rows = db.query(ModelVersion).order_by(ModelVersion.created_at.desc()).all()
    return [
        {
            "id": row.id,
            "name": row.name,
            "model_type": row.model_type,
            "created_at": row.created_at,
            "is_active": row.is_active,
            "metadata": row.model_metadata,
        }
        for row in rows
    ]


@router.get("/predictions/{reference_id}")
def read_prediction(
    reference_id: int,
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(ml_reader),
) -> dict:
    row = (
        db.query(MLPrediction)
        .filter(MLPrediction.event_id == reference_id)
        .one_or_none()
    )
    if row is None:
        not_found("ML_PREDICTION_NOT_FOUND", "ML prediction not found.")
    return {
        "event_id": row.event_id,
        "prediction": row.prediction,
        "attack_probability": row.attack_probability,
        "ml_score": row.ml_score,
        "model_version": row.model_version,
        "status": row.status,
    }


@router.get("/anomalies/{reference_id}")
def read_anomaly(
    reference_id: int,
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(ml_reader),
) -> dict:
    row = (
        db.query(AnomalyResult)
        .filter(AnomalyResult.event_id == reference_id)
        .one_or_none()
    )
    if row is None:
        not_found("ANOMALY_RESULT_NOT_FOUND", "Anomaly result not found.")
    return {
        "event_id": row.event_id,
        "is_anomaly": row.is_anomaly,
        "raw_anomaly_score": row.raw_anomaly_score,
        "normalized_anomaly_risk": row.normalized_anomaly_risk,
        "model_version": row.model_version,
        "status": row.status,
    }


@router.get("/explanations/{reference_id}")
def read_explanation(
    reference_id: int,
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(ml_reader),
) -> dict:
    row = (
        db.query(MLPrediction)
        .filter(MLPrediction.event_id == reference_id)
        .one_or_none()
    )
    if row is None:
        not_found("ML_EXPLANATION_NOT_FOUND", "ML explanation not found.")
    return {
        "event_id": row.event_id,
        "model_version": row.model_version,
        "status": row.status,
        "interpretation": (
            "SHAP values describe contribution to the model prediction; "
            "they do not establish real-world causality."
        ),
        "top_factors": row.explanation,
    }
