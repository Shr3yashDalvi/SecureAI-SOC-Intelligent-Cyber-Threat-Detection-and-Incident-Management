"""Incident assignment, notes, actions, transitions, and evidence assembly."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.alerts.policy import supporting_threats
from app.alerts.service import employee_code_for, feature_evidence
from app.core.exceptions import conflict, forbidden, not_found
from app.database.event_types import FILE_DOWNLOAD
from app.database.models import (
    Alert,
    Incident,
    IncidentAction,
    IncidentNote,
    RiskAssessment,
    RuleResult,
    SecurityEvent,
)
from app.incidents.workflow import RESPONSE_ACTION_TYPES, can_transition
from app.services.audit import write_audit_log
from app.services.auth import get_user_role_code, load_user_by_id


def get_incident(db: Session, incident_id: int) -> Incident:
    incident = db.query(Incident).filter(Incident.id == incident_id).one_or_none()
    if incident is None:
        not_found("INCIDENT_NOT_FOUND", "Incident not found.")
    return incident


def assign_incident(
    db: Session,
    incident: Incident,
    *,
    assigned_to: int,
    actor_id: int,
    ip_address: str | None = None,
) -> Incident:
    assignee = load_user_by_id(db, assigned_to)
    if assignee is None:
        not_found("USER_NOT_FOUND", "Assignee not found.")
    role = get_user_role_code(assignee)
    if role not in {"SECURITY_ANALYST", "ADMIN"}:
        conflict("INVALID_ASSIGNEE", "Incidents can only be assigned to a security analyst or admin.")
    old = {"status": incident.status, "assigned_to": incident.assigned_to}
    incident.assigned_to = assigned_to
    if incident.status == "NEW":
        incident.status = "ASSIGNED"
    incident.updated_at = datetime.now(UTC)
    write_audit_log(
        db,
        action="INCIDENT_ASSIGNED",
        resource_type="incident",
        resource_id=str(incident.id),
        actor_id=actor_id,
        old_value=old,
        new_value={"status": incident.status, "assigned_to": assigned_to},
        ip_address=ip_address,
    )
    db.flush()
    return incident


def add_note(
    db: Session,
    incident: Incident,
    *,
    body: str,
    author_id: int,
    ip_address: str | None = None,
) -> IncidentNote:
    note = IncidentNote(incident_id=incident.id, author_id=author_id, body=body.strip())
    db.add(note)
    incident.updated_at = datetime.now(UTC)
    db.flush()
    write_audit_log(
        db,
        action="INCIDENT_NOTE_ADDED",
        resource_type="incident",
        resource_id=str(incident.id),
        actor_id=author_id,
        new_value={"note_id": note.id},
        ip_address=ip_address,
    )
    db.flush()
    return note


def record_action(
    db: Session,
    incident: Incident,
    *,
    action_type: str,
    recommended_by: int,
    actor_role: str,
    details: dict[str, Any] | None = None,
    approve: bool = False,
    simulate: bool = True,
    ip_address: str | None = None,
) -> IncidentAction:
    code = action_type.upper()
    if code not in RESPONSE_ACTION_TYPES:
        conflict("INVALID_ACTION_TYPE", "Unknown response action type.")

    status = "RECOMMENDED"
    approved_by = None
    executed_at = None
    if approve:
        if actor_role != "ADMIN":
            forbidden("FORBIDDEN", "Only an admin may approve a response action.")
        approved_by = recommended_by
        # Version 1 default: safe simulation. Never auto-execute from risk/ML.
        status = "SIMULATED" if simulate or code == "BLOCK_IP" else "APPROVED"
        if status == "SIMULATED":
            executed_at = datetime.now(UTC)

    action = IncidentAction(
        incident_id=incident.id,
        action_type=code,
        status=status,
        recommended_by=recommended_by,
        approved_by=approved_by,
        details=details or {},
        executed_at=executed_at,
    )
    db.add(action)
    incident.updated_at = datetime.now(UTC)
    db.flush()
    write_audit_log(
        db,
        action="INCIDENT_ACTION_RECORDED" if status == "RECOMMENDED" else f"RESPONSE_ACTION_{status}",
        resource_type="incident",
        resource_id=str(incident.id),
        actor_id=recommended_by,
        new_value={"action_id": action.id, "action_type": code, "status": status},
        ip_address=ip_address,
    )
    db.flush()
    return action


def change_status(
    db: Session,
    incident: Incident,
    nxt: str,
    *,
    actor_id: int,
    ip_address: str | None = None,
) -> Incident:
    target = nxt.upper()
    if not can_transition(incident.status, target):
        conflict(
            "INVALID_TRANSITION",
            f"Cannot change incident status from {incident.status} to {target}.",
        )
    old = incident.status
    incident.status = target
    incident.updated_at = datetime.now(UTC)
    if target == "RESOLVED":
        incident.resolved_at = datetime.now(UTC)
    action = "INCIDENT_STATUS_CHANGED"
    if target == "RESOLVED":
        action = "INCIDENT_RESOLVED"
    elif target == "CLOSED":
        action = "INCIDENT_CLOSED"
    write_audit_log(
        db,
        action=action,
        resource_type="incident",
        resource_id=str(incident.id),
        actor_id=actor_id,
        old_value={"status": old},
        new_value={"status": target},
        ip_address=ip_address,
    )
    db.flush()
    return incident


def _triggered_flags(db: Session, event_id: int) -> dict[str, bool]:
    from app.detection.rules.engine import ALL_THREATS

    flags = {name: False for name in ALL_THREATS}
    rows = db.query(RuleResult).filter(RuleResult.event_id == event_id, RuleResult.triggered.is_(True)).all()
    for row in rows:
        details = row.details if isinstance(row.details, dict) else {}
        threat = details.get("threat_type")
        if threat in flags:
            flags[str(threat)] = True
    return flags


def build_timeline(db: Session, incident: Incident) -> list[dict[str, Any]]:
    alert = incident.alert
    event = db.query(SecurityEvent).filter(SecurityEvent.id == alert.event_id).one()
    items: list[dict[str, Any]] = []
    if alert.user_id is None:
        window_events = [event]
    else:
        start = event.occurred_at - timedelta(hours=8)
        end = event.occurred_at + timedelta(hours=1)
        window_events = (
            db.query(SecurityEvent)
            .filter(
                SecurityEvent.user_id == alert.user_id,
                SecurityEvent.occurred_at >= start,
                SecurityEvent.occurred_at <= end,
            )
            .order_by(SecurityEvent.occurred_at.asc(), SecurityEvent.id.asc())
            .all()
        )

    download_events = [row for row in window_events if row.event_type == FILE_DOWNLOAD]
    other_events = [row for row in window_events if row.event_type != FILE_DOWNLOAD]

    for row in other_events:
        items.append(
            {
                "kind": "event",
                "occurred_at": row.occurred_at,
                "label": row.event_type,
                "event_type": row.event_type,
                "count": 1,
                "details": {
                    "id": row.id,
                    "device_id": row.device_id,
                    "city": row.city,
                    "source_ip": row.source_ip,
                },
            }
        )

    if download_events:
        sensitive = 0
        for row in download_events:
            meta = row.event_metadata or {}
            if str(meta.get("sensitivity", "")).upper() in {"CONFIDENTIAL", "RESTRICTED"}:
                sensitive += 1
        items.append(
            {
                "kind": "event_summary",
                "occurred_at": download_events[0].occurred_at,
                "label": f"{len(download_events)} FILE_DOWNLOAD events in attack window",
                "event_type": FILE_DOWNLOAD,
                "count": len(download_events),
                "details": {
                    "sensitive_count": sensitive,
                    "first_id": download_events[0].id,
                    "last_id": download_events[-1].id,
                },
            }
        )

    rules = (
        db.query(RuleResult)
        .filter(RuleResult.event_id == event.id, RuleResult.triggered.is_(True))
        .order_by(RuleResult.id.asc())
        .all()
    )
    for row in rules:
        details = row.details if isinstance(row.details, dict) else {}
        items.append(
            {
                "kind": "rule",
                "occurred_at": row.created_at,
                "label": details.get("threat_type") or row.rule_code,
                "event_type": details.get("threat_type"),
                "count": 1,
                "details": {"rule_code": row.rule_code, **details},
            }
        )

    assessment = alert.risk_assessment
    if assessment is not None:
        items.append(
            {
                "kind": "risk",
                "occurred_at": assessment.created_at,
                "label": (
                    f"{assessment.calculation_mode} risk "
                    f"{assessment.risk_level} ({assessment.display_score})"
                ),
                "event_type": assessment.risk_level,
                "count": 1,
                "details": {
                    "calculation_mode": assessment.calculation_mode,
                    "final_risk": assessment.final_risk,
                    "ml_score": assessment.ml_score,
                    "anomaly_score": assessment.anomaly_score,
                },
            }
        )
    items.append(
        {
            "kind": "alert",
            "occurred_at": alert.created_at,
            "label": f"Alert {alert.alert_code} created",
            "event_type": "ALERT_CREATED",
            "count": 1,
            "details": {"alert_id": alert.id, "status": alert.status},
        }
    )
    items.append(
        {
            "kind": "incident",
            "occurred_at": incident.created_at,
            "label": f"Incident {incident.incident_code} created",
            "event_type": "INCIDENT_CREATED",
            "count": 1,
            "details": {"incident_id": incident.id, "status": incident.status},
        }
    )
    items.sort(key=lambda item: (item["occurred_at"] is None, item["occurred_at"], item["kind"]))
    return items


def serialize_incident(db: Session, incident: Incident, *, detail: bool = False) -> dict[str, Any]:
    alert: Alert = incident.alert
    assessment: RiskAssessment | None = alert.risk_assessment
    event = alert.event
    prediction = event.ml_prediction
    anomaly = event.anomaly_result
    assignee_code = employee_code_for(db, incident.assigned_to)
    payload: dict[str, Any] = {
        "id": incident.id,
        "incident_code": incident.incident_code,
        "alert_id": incident.alert_id,
        "title": incident.title,
        "description": incident.description,
        "threat_type": incident.threat_type,
        "severity": incident.severity,
        "risk_score": incident.risk_score,
        "assigned_to": incident.assigned_to,
        "assigned_employee_code": assignee_code,
        "status": incident.status,
        "created_at": incident.created_at,
        "updated_at": incident.updated_at,
        "resolved_at": incident.resolved_at,
        "employee_code": employee_code_for(db, alert.user_id),
    }
    if not detail:
        return payload

    flags = _triggered_flags(db, alert.event_id)
    rules = (
        db.query(RuleResult)
        .filter(RuleResult.event_id == alert.event_id, RuleResult.triggered.is_(True))
        .all()
    )
    payload.update(
        {
            "calculation_mode": assessment.calculation_mode if assessment else "PRE_ML",
            "rule_score": assessment.rule_score if assessment else None,
            "behaviour_score": assessment.behaviour_score if assessment else None,
            "ml_score": assessment.ml_score if assessment else None,
            "anomaly_score": assessment.anomaly_score if assessment else None,
            "rf_prediction": prediction.prediction if prediction else None,
            "rf_status": prediction.status if prediction else None,
            "rf_model_version": assessment.rf_model_version if assessment else None,
            "if_status": anomaly.status if anomaly else None,
            "if_model_version": assessment.if_model_version if assessment else None,
            "raw_anomaly_score": anomaly.raw_anomaly_score if anomaly else None,
            "shap_top_factors": prediction.explanation if prediction else [],
            "base_risk": assessment.base_risk if assessment else None,
            "final_risk": assessment.final_risk if assessment else None,
            "risk_level": assessment.risk_level if assessment else incident.severity,
            "supporting_threats": supporting_threats(flags, incident.threat_type),
            "features": feature_evidence(db, alert.event_id),
            "triggered_rules": [
                {
                    "rule_code": row.rule_code,
                    "threat_type": (row.details or {}).get("threat_type"),
                    "score_contribution": row.score_contribution,
                    "details": row.details,
                    "explanation": row.explanation,
                }
                for row in rules
            ],
            "timeline": build_timeline(db, incident),
            "notes": [
                {
                    "id": note.id,
                    "incident_id": note.incident_id,
                    "author_id": note.author_id,
                    "body": note.body,
                    "created_at": note.created_at,
                }
                for note in sorted(incident.notes, key=lambda n: n.created_at)
            ],
            "actions": [
                {
                    "id": action.id,
                    "incident_id": action.incident_id,
                    "action_type": action.action_type,
                    "status": action.status,
                    "recommended_by": action.recommended_by,
                    "approved_by": action.approved_by,
                    "details": action.details,
                    "created_at": action.created_at,
                    "executed_at": action.executed_at,
                }
                for action in sorted(incident.actions, key=lambda a: a.created_at)
            ],
            "alert_code": alert.alert_code,
            "alert_status": alert.status,
        }
    )
    return payload
