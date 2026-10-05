"""End-to-end detection pipeline: features → rules → behaviour → PRE-ML risk."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.alerts.service import apply_alert_policy
from app.database.models import Alert, EventFeatureSnapshot, Incident, RiskAssessment, RuleResult, SecurityEvent
from app.detection.behaviour import score_behaviour
from app.detection.features import compute_features_for_event
from app.detection.risk import calculate_pre_ml_risk
from app.detection.rules.engine import evaluate_rules
from app.detection.schemas import BehaviourEvaluation, FeatureVector, RiskEvaluation, RuleEvaluation


@dataclass
class PipelineResult:
    features: FeatureVector
    snapshot: EventFeatureSnapshot
    rules: RuleEvaluation
    behaviour: BehaviourEvaluation
    risk: RiskEvaluation
    risk_assessment: RiskAssessment
    alert: Alert | None = None
    incident: Incident | None = None


def _upsert_snapshot(
    db: Session,
    *,
    event: SecurityEvent,
    features: FeatureVector,
) -> EventFeatureSnapshot:
    existing = (
        db.query(EventFeatureSnapshot)
        .filter(EventFeatureSnapshot.reference_event_id == event.id)
        .one_or_none()
    )
    values = features.as_dict()
    if existing is None:
        snapshot = EventFeatureSnapshot(
            user_id=event.user_id,
            reference_event_id=event.id,
            reference_time=event.occurred_at,
            **values,
        )
        db.add(snapshot)
    else:
        snapshot = existing
        snapshot.user_id = event.user_id
        snapshot.reference_time = event.occurred_at
        for key, value in values.items():
            setattr(snapshot, key, value)
    db.flush()
    return snapshot


def _replace_rule_results(
    db: Session,
    *,
    event: SecurityEvent,
    evaluation: RuleEvaluation,
) -> None:
    db.query(RuleResult).filter(RuleResult.event_id == event.id).delete()
    for row in evaluation.results:
        details = dict(row.get("details") or {})
        if row.get("threat_type"):
            details.setdefault("threat_type", row["threat_type"])
        db.add(
            RuleResult(
                event_id=event.id,
                rule_code=row["rule_code"],
                triggered=bool(row["triggered"]),
                score_contribution=int(row["score_contribution"]),
                severity=row.get("severity"),
                details=details,
                explanation=row.get("explanation"),
            )
        )
    db.flush()


def _upsert_risk(
    db: Session,
    *,
    event: SecurityEvent,
    risk: RiskEvaluation,
) -> RiskAssessment:
    existing = db.query(RiskAssessment).filter(RiskAssessment.event_id == event.id).one_or_none()
    if existing is None:
        row = RiskAssessment(event_id=event.id)
        db.add(row)
    else:
        row = existing
    row.ml_score = risk.ml_score
    row.anomaly_score = risk.anomaly_score
    row.rule_score = risk.rule_score
    row.behaviour_score = risk.behaviour_score
    row.base_risk = risk.base_risk
    row.final_risk = risk.final_risk
    row.display_score = risk.display_score
    row.risk_level = risk.risk_level
    row.risk_floor_applied = risk.risk_floor_applied
    row.risk_floor_reason = risk.risk_floor_reason
    row.completeness = "PARTIAL"
    row.calculation_mode = risk.calculation_mode
    row.weight_profile = risk.weight_profile
    db.flush()
    return row


def process_security_event(db: Session, event_id: int) -> PipelineResult:
    """Idempotent pipeline: features → rules → behaviour → PRE-ML risk → alert/incident policy."""
    event = db.query(SecurityEvent).filter(SecurityEvent.id == event_id).one()
    features = compute_features_for_event(db, event)
    snapshot = _upsert_snapshot(db, event=event, features=features)
    rules = evaluate_rules(db, features=features, reference_event=event, settings=get_settings())
    _replace_rule_results(db, event=event, evaluation=rules)
    behaviour = score_behaviour(db, user_id=event.user_id, features=features)
    risk = calculate_pre_ml_risk(
        rule_score=rules.rule_score,
        behaviour_score=behaviour.behaviour_score,
        triggered_threats=rules.triggered_threats,
        settings=get_settings(),
    )
    assessment = _upsert_risk(db, event=event, risk=risk)
    alert, incident = apply_alert_policy(db, assessment)
    db.commit()
    db.refresh(snapshot)
    db.refresh(assessment)
    if alert is not None:
        db.refresh(alert)
    if incident is not None:
        db.refresh(incident)
    return PipelineResult(
        features=features,
        snapshot=snapshot,
        rules=rules,
        behaviour=behaviour,
        risk=risk,
        risk_assessment=assessment,
        alert=alert,
        incident=incident,
    )
