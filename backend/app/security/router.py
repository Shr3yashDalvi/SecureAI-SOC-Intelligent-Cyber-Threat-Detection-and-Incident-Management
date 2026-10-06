from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, require_any_role
from app.core.exceptions import not_found
from app.database.models import EventFeatureSnapshot, RiskAssessment, RuleResult, SecurityEvent
from app.database.session import get_db
from app.detection.service import process_security_event

router = APIRouter(prefix="/security", tags=["security"])


@router.post("/process/{event_id}")
def process_event(
    event_id: int,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_any_role("ADMIN", "SECURITY_ANALYST")),
) -> dict:
    event = db.query(SecurityEvent).filter(SecurityEvent.id == event_id).one_or_none()
    if event is None:
        not_found("EVENT_NOT_FOUND", "Security event not found.")
    result = process_security_event(db, event_id)
    return {
        "event_id": event_id,
        "features": result.features.as_dict(),
        "rule_score": result.rules.rule_score,
        "triggered_threats": result.rules.triggered_threats,
        "behaviour_score": result.behaviour.behaviour_score,
        "risk": {
            "base_risk": result.risk.base_risk,
            "final_risk": result.risk.final_risk,
            "risk_level": result.risk.risk_level,
            "calculation_mode": result.risk.calculation_mode,
            "ml_score": result.risk.ml_score,
            "anomaly_score": result.risk.anomaly_score,
            "risk_floor_applied": result.risk.risk_floor_applied,
            "risk_floor_reason": result.risk.risk_floor_reason,
            "rf_model_version": result.random_forest.model_version,
            "if_model_version": result.isolation_forest.model_version,
        },
        "random_forest": {
            "status": result.random_forest.status,
            "prediction": result.random_forest.prediction,
            "attack_probability": result.random_forest.attack_probability,
            "ml_score": result.random_forest.ml_score,
            "model_version": result.random_forest.model_version,
            "top_factors": [
                factor.as_dict() for factor in result.random_forest.explanation
            ],
        },
        "isolation_forest": {
            "status": result.isolation_forest.status,
            "is_anomaly": result.isolation_forest.is_anomaly,
            "raw_anomaly_score": result.isolation_forest.raw_anomaly_score,
            "normalized_anomaly_risk": (
                result.isolation_forest.normalized_anomaly_risk
            ),
            "model_version": result.isolation_forest.model_version,
        },
        "alert_id": result.alert.id if result.alert else None,
        "incident_id": result.incident.id if result.incident else None,
    }


@router.get("/events")
def list_events(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_any_role("ADMIN", "SECURITY_ANALYST")),
) -> list[dict]:
    rows = db.query(SecurityEvent).order_by(SecurityEvent.occurred_at.desc()).limit(limit).all()
    return [
        {
            "id": row.id,
            "event_id": row.event_id,
            "user_id": row.user_id,
            "event_type": row.event_type,
            "occurred_at": row.occurred_at,
            "resource": row.resource,
        }
        for row in rows
    ]


@router.get("/features/{user_id}")
def list_features(
    user_id: int,
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_any_role("ADMIN", "SECURITY_ANALYST")),
) -> list[dict]:
    rows = (
        db.query(EventFeatureSnapshot)
        .filter(EventFeatureSnapshot.user_id == user_id)
        .order_by(EventFeatureSnapshot.reference_time.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": row.id,
            "reference_event_id": row.reference_event_id,
            "reference_time": row.reference_time,
            "failed_logins_5_min": row.failed_logins_5_min,
            "downloads_10_min": row.downloads_10_min,
            "admin_access_attempt": row.admin_access_attempt,
        }
        for row in rows
    ]


@router.get("/rule-results")
def list_rule_results(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_any_role("ADMIN", "SECURITY_ANALYST")),
) -> list[dict]:
    rows = db.query(RuleResult).order_by(RuleResult.created_at.desc()).limit(limit).all()
    return [
        {
            "id": row.id,
            "event_id": row.event_id,
            "rule_code": row.rule_code,
            "triggered": row.triggered,
            "score_contribution": row.score_contribution,
            "details": row.details,
        }
        for row in rows
    ]


@router.get("/risk-assessments")
def list_risk_assessments(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_any_role("ADMIN", "SECURITY_ANALYST")),
) -> list[dict]:
    _ = auth
    rows = db.query(RiskAssessment).order_by(RiskAssessment.created_at.desc()).limit(limit).all()
    return [
        {
            "id": row.id,
            "event_id": row.event_id,
            "rule_score": row.rule_score,
            "behaviour_score": row.behaviour_score,
            "ml_score": row.ml_score,
            "anomaly_score": row.anomaly_score,
            "base_risk": row.base_risk,
            "final_risk": row.final_risk,
            "risk_level": row.risk_level,
            "calculation_mode": row.calculation_mode,
            "risk_floor_applied": row.risk_floor_applied,
            "risk_floor_reason": row.risk_floor_reason,
        }
        for row in rows
    ]
