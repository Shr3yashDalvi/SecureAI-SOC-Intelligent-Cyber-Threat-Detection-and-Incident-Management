"""Alert creation, idempotency, and analyst acknowledgement."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.alerts.policy import (
    ALERT_STATUSES,
    primary_threat_from_triggered,
    should_create_alert,
    should_create_incident,
    should_mark_suspicious,
    supporting_threats,
)
from app.core.exceptions import conflict, not_found
from app.database.models import (
    Alert,
    EventFeatureSnapshot,
    Incident,
    RiskAssessment,
    RuleResult,
    SecurityEvent,
    User,
)
from app.services.audit import write_audit_log


def _next_public_code(db: Session, model: type, field_name: str, prefix: str) -> str:
    current_max = db.query(func.max(model.id)).scalar() or 0
    return f"{prefix}-{int(current_max) + 1:04d}"


def triggered_map(db: Session, event_id: int) -> dict[str, bool]:
    rows = db.query(RuleResult).filter(RuleResult.event_id == event_id, RuleResult.triggered.is_(True)).all()
    out: dict[str, bool] = {}
    for row in rows:
        threat = None
        if isinstance(row.details, dict):
            threat = row.details.get("threat_type")
        out[str(threat or row.rule_code)] = True
    # Prefer persisted threat names from rule_code mapping stored in details.
    for row in rows:
        details = row.details if isinstance(row.details, dict) else {}
        threat = details.get("threat_type")
        if threat:
            out[str(threat)] = True
    return out


def _triggered_from_rules(db: Session, event_id: int) -> dict[str, bool]:
    from app.detection.rules.engine import ALL_THREATS

    flags = {name: False for name in ALL_THREATS}
    rows = db.query(RuleResult).filter(RuleResult.event_id == event_id, RuleResult.triggered.is_(True)).all()
    for row in rows:
        details = row.details if isinstance(row.details, dict) else {}
        threat = details.get("threat_type")
        if threat in flags:
            flags[str(threat)] = True
        elif row.rule_code in flags:
            flags[row.rule_code] = True
    return flags


def employee_code_for(db: Session, user_id: int | None) -> str | None:
    if user_id is None:
        return None
    user = db.query(User).filter(User.id == user_id).one_or_none()
    return user.employee_code if user else None


def feature_evidence(db: Session, event_id: int) -> dict[str, Any]:
    snap = (
        db.query(EventFeatureSnapshot)
        .filter(EventFeatureSnapshot.reference_event_id == event_id)
        .one_or_none()
    )
    if snap is None:
        return {}
    return {
        "failed_logins_5_min": snap.failed_logins_5_min,
        "failed_logins_30_min": snap.failed_logins_30_min,
        "login_hour": snap.login_hour,
        "is_off_hours": snap.is_off_hours,
        "is_known_device": snap.is_known_device,
        "is_new_location": snap.is_new_location,
        "downloads_10_min": snap.downloads_10_min,
        "sensitive_downloads_10_min": snap.sensitive_downloads_10_min,
        "admin_access_attempt": snap.admin_access_attempt,
        "restricted_access_attempt": snap.restricted_access_attempt,
        "requests_5_min": snap.requests_5_min,
        "bytes_transferred": snap.bytes_transferred,
        "downloads_8h": snap.downloads_8h,
        "sensitive_downloads_8h": snap.sensitive_downloads_8h,
    }


def _risk_display(assessment: RiskAssessment) -> int:
    if assessment.display_score is not None:
        return int(assessment.display_score)
    if assessment.final_risk is not None:
        return int(round(float(assessment.final_risk)))
    return 0


def create_incident_for_alert(
    db: Session,
    alert: Alert,
    *,
    actor_id: int | None = None,
    ip_address: str | None = None,
) -> Incident:
    existing = db.query(Incident).filter(Incident.alert_id == alert.id).one_or_none()
    if existing is not None:
        return existing

    employee = employee_code_for(db, alert.user_id) or "unknown user"
    mode = (
        alert.risk_assessment.calculation_mode
        if alert.risk_assessment is not None
        else "risk"
    )
    title = f"{alert.threat_type.replace('_', ' ').title()} — {employee}"
    incident = Incident(
        incident_code=_next_public_code(db, Incident, "incident_code", "INC"),
        alert_id=alert.id,
        title=title,
        description=(
            f"System-generated incident from {alert.alert_code}. "
            f"Primary threat {alert.threat_type} with {mode} risk "
            f"{alert.risk_score} ({alert.severity})."
        ),
        threat_type=alert.threat_type,
        severity=alert.severity,
        risk_score=alert.risk_score,
        status="NEW",
    )
    db.add(incident)
    db.flush()
    incident.incident_code = f"INC-{incident.id:04d}"
    if alert.status != "CLOSED":
        alert.status = "ESCALATED"
    write_audit_log(
        db,
        action="INCIDENT_CREATED",
        resource_type="incident",
        resource_id=str(incident.id),
        actor_id=actor_id,
        new_value={"incident_code": incident.incident_code, "alert_id": alert.id},
        ip_address=ip_address,
    )
    db.flush()
    return incident


def apply_alert_policy(
    db: Session,
    assessment: RiskAssessment,
    *,
    actor_id: int | None = None,
    ip_address: str | None = None,
) -> tuple[Alert | None, Incident | None]:
    event = db.query(SecurityEvent).filter(SecurityEvent.id == assessment.event_id).one()
    level = (assessment.risk_level or "").upper()
    event.processing_status = "ANALYZED"
    if should_mark_suspicious(level):
        event.is_suspicious = True

    if not should_create_alert(level):
        db.flush()
        return None, None

    existing = (
        db.query(Alert)
        .filter(Alert.risk_assessment_id == assessment.id)
        .one_or_none()
    )
    if existing is not None:
        existing.risk_score = _risk_display(assessment)
        existing.severity = level
        incident = existing.incident
        if should_create_incident(level) and incident is None:
            incident = create_incident_for_alert(
                db, existing, actor_id=actor_id, ip_address=ip_address
            )
        elif incident is not None:
            incident.risk_score = existing.risk_score
            incident.severity = existing.severity
        db.flush()
        return existing, incident

    flags = _triggered_from_rules(db, event.id)
    threat = primary_threat_from_triggered(flags)
    score = _risk_display(assessment)
    alert = Alert(
        alert_code=_next_public_code(db, Alert, "alert_code", "ALT"),
        event_id=event.id,
        user_id=event.user_id,
        risk_assessment_id=assessment.id,
        threat_type=threat,
        risk_score=score,
        severity=level,
        status="NEW",
    )
    db.add(alert)
    db.flush()
    alert.alert_code = f"ALT-{alert.id:04d}"
    write_audit_log(
        db,
        action="ALERT_CREATED",
        resource_type="alert",
        resource_id=str(alert.id),
        actor_id=actor_id,
        new_value={
            "alert_code": alert.alert_code,
            "severity": alert.severity,
            "threat_type": alert.threat_type,
            "risk_assessment_id": assessment.id,
        },
        ip_address=ip_address,
    )

    incident = None
    if should_create_incident(level):
        incident = create_incident_for_alert(
            db, alert, actor_id=actor_id, ip_address=ip_address
        )
    db.flush()
    return alert, incident


def get_alert(db: Session, alert_id: int) -> Alert:
    alert = db.query(Alert).filter(Alert.id == alert_id).one_or_none()
    if alert is None:
        not_found("ALERT_NOT_FOUND", "Alert not found.")
    return alert


def acknowledge_alert(
    db: Session,
    alert: Alert,
    *,
    actor_id: int,
    ip_address: str | None = None,
) -> Alert:
    if alert.status == "CLOSED":
        conflict("INVALID_TRANSITION", "A closed alert cannot be acknowledged.")
    old = alert.status
    alert.acknowledged_by = actor_id
    alert.acknowledged_at = datetime.now(UTC)
    if alert.status == "NEW":
        alert.status = "ACKNOWLEDGED"
    write_audit_log(
        db,
        action="ALERT_ACKNOWLEDGED",
        resource_type="alert",
        resource_id=str(alert.id),
        actor_id=actor_id,
        old_value={"status": old},
        new_value={"status": alert.status, "acknowledged_by": actor_id},
        ip_address=ip_address,
    )
    db.flush()
    return alert


def update_alert_status(
    db: Session,
    alert: Alert,
    status: str,
    *,
    actor_id: int,
    ip_address: str | None = None,
) -> Alert:
    nxt = status.upper()
    if nxt not in ALERT_STATUSES:
        conflict("INVALID_TRANSITION", "Unknown alert status.")
    current = alert.status
    allowed = {
        "NEW": {"ACKNOWLEDGED", "ESCALATED", "CLOSED"},
        "ACKNOWLEDGED": {"ESCALATED", "CLOSED"},
        "ESCALATED": {"CLOSED"},
        "CLOSED": set(),
    }
    if nxt == current:
        return alert
    if nxt not in allowed.get(current, set()):
        conflict("INVALID_TRANSITION", f"Cannot change alert status from {current} to {nxt}.")
    if nxt == "ACKNOWLEDGED":
        return acknowledge_alert(db, alert, actor_id=actor_id, ip_address=ip_address)
    if nxt == "ESCALATED":
        create_incident_for_alert(db, alert, actor_id=actor_id, ip_address=ip_address)
        db.flush()
        return alert
    old = alert.status
    alert.status = nxt
    write_audit_log(
        db,
        action="ALERT_STATUS_CHANGED",
        resource_type="alert",
        resource_id=str(alert.id),
        actor_id=actor_id,
        old_value={"status": old},
        new_value={"status": nxt},
        ip_address=ip_address,
    )
    db.flush()
    return alert


def serialize_alert(db: Session, alert: Alert, *, detail: bool = False) -> dict[str, Any]:
    assessment = alert.risk_assessment
    event = alert.event
    prediction = event.ml_prediction
    anomaly = event.anomaly_result
    flags = _triggered_from_rules(db, alert.event_id)
    payload: dict[str, Any] = {
        "id": alert.id,
        "alert_code": alert.alert_code,
        "event_id": alert.event_id,
        "risk_assessment_id": alert.risk_assessment_id,
        "user_id": alert.user_id,
        "employee_code": employee_code_for(db, alert.user_id),
        "threat_type": alert.threat_type,
        "risk_score": alert.risk_score,
        "severity": alert.severity,
        "status": alert.status,
        "created_at": alert.created_at,
        "acknowledged_by": alert.acknowledged_by,
        "acknowledged_at": alert.acknowledged_at,
    }
    if detail:
        payload.update(
            {
                "calculation_mode": assessment.calculation_mode if assessment else None,
                "rule_score": assessment.rule_score if assessment else None,
                "behaviour_score": assessment.behaviour_score if assessment else None,
                "ml_score": assessment.ml_score if assessment else None,
                "anomaly_score": assessment.anomaly_score if assessment else None,
                "rf_prediction": prediction.prediction if prediction else None,
                "rf_status": prediction.status if prediction else None,
                "rf_model_version": (
                    assessment.rf_model_version if assessment else None
                ),
                "if_status": anomaly.status if anomaly else None,
                "if_model_version": (
                    assessment.if_model_version if assessment else None
                ),
                "raw_anomaly_score": (
                    anomaly.raw_anomaly_score if anomaly else None
                ),
                "shap_top_factors": prediction.explanation if prediction else [],
                "base_risk": assessment.base_risk if assessment else None,
                "final_risk": assessment.final_risk if assessment else None,
                "risk_level": assessment.risk_level if assessment else alert.severity,
                "supporting_threats": supporting_threats(flags, alert.threat_type),
                "features": feature_evidence(db, alert.event_id),
                "incident_id": alert.incident.id if alert.incident else None,
                "incident_code": alert.incident.incident_code if alert.incident else None,
            }
        )
    return payload
