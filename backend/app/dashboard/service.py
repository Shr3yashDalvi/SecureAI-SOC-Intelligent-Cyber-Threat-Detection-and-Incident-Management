from __future__ import annotations

from collections import Counter
from datetime import UTC, datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database.models import (
    Alert,
    Incident,
    RiskAssessment,
    Role,
    SecurityEvent,
    User,
    UserRole,
)

RISK_LEVELS = ("SAFE", "LOW", "MEDIUM", "HIGH", "CRITICAL")
THREAT_TYPES = (
    "BRUTE_FORCE",
    "SUSPICIOUS_LOGIN",
    "UNAUTHORIZED_ACCESS",
    "MASS_DOWNLOAD",
    "POSSIBLE_DATA_EXFILTRATION",
    "POSSIBLE_ACCOUNT_TAKEOVER",
)
OPEN_INCIDENT_STATUSES = (
    "NEW",
    "ASSIGNED",
    "UNDER_INVESTIGATION",
    "CONFIRMED_THREAT",
    "CONTAINED",
)


def _distribution(
    db: Session,
    *,
    model: type,
    column,
    names: tuple[str, ...],
) -> list[dict[str, int | str]]:
    counts = dict(db.query(column, func.count(model.id)).group_by(column).all())
    return [{"name": name, "count": int(counts.get(name, 0))} for name in names]


def _activity_trend(
    db: Session,
    *,
    now: datetime,
) -> list[dict[str, int | str]]:
    first_day = (now - timedelta(days=6)).date()
    cutoff = datetime.combine(first_day, datetime.min.time(), tzinfo=UTC)
    rows = (
        db.query(SecurityEvent.occurred_at, RiskAssessment.risk_level)
        .outerjoin(RiskAssessment, RiskAssessment.event_id == SecurityEvent.id)
        .filter(SecurityEvent.occurred_at >= cutoff)
        .all()
    )
    event_counts: Counter[str] = Counter()
    high_risk_counts: Counter[str] = Counter()
    for occurred_at, risk_level in rows:
        key = occurred_at.date().isoformat()
        event_counts[key] += 1
        if risk_level in {"HIGH", "CRITICAL"}:
            high_risk_counts[key] += 1
    return [
        {
            "date": (first_day + timedelta(days=offset)).isoformat(),
            "event_count": event_counts[(first_day + timedelta(days=offset)).isoformat()],
            "high_risk_count": high_risk_counts[
                (first_day + timedelta(days=offset)).isoformat()
            ],
        }
        for offset in range(7)
    ]


def _recent_events(db: Session) -> list[dict]:
    rows = (
        db.query(SecurityEvent, User.employee_code)
        .outerjoin(User, User.id == SecurityEvent.user_id)
        .order_by(SecurityEvent.occurred_at.desc(), SecurityEvent.id.desc())
        .limit(12)
        .all()
    )
    return [
        {
            "id": event.id,
            "event_id": event.event_id,
            "occurred_at": event.occurred_at,
            "event_type": event.event_type,
            "employee_code": employee_code,
            "resource": event.resource,
            "is_suspicious": event.is_suspicious,
        }
        for event, employee_code in rows
    ]


def _high_risk_users(db: Session) -> list[dict]:
    alerts = (
        db.query(Alert, User.employee_code)
        .join(User, User.id == Alert.user_id)
        .filter(Alert.severity.in_(("HIGH", "CRITICAL")))
        .order_by(Alert.risk_score.desc(), Alert.created_at.desc(), Alert.id.desc())
        .all()
    )
    seen: set[int] = set()
    result: list[dict] = []
    for alert, employee_code in alerts:
        if alert.user_id is None or alert.user_id in seen:
            continue
        seen.add(alert.user_id)
        active_alerts = (
            db.query(Alert)
            .filter(Alert.user_id == alert.user_id, Alert.status != "CLOSED")
            .count()
        )
        open_incidents = (
            db.query(Incident)
            .join(Alert, Alert.id == Incident.alert_id)
            .filter(
                Alert.user_id == alert.user_id,
                Incident.status.in_(OPEN_INCIDENT_STATUSES),
            )
            .count()
        )
        result.append(
            {
                "user_id": alert.user_id,
                "employee_code": employee_code,
                "risk_score": alert.risk_score,
                "risk_level": alert.severity,
                "primary_threat": alert.threat_type,
                "active_alerts": active_alerts,
                "open_incidents": open_incidents,
            }
        )
        if len(result) == 8:
            break
    return result


def build_overview(db: Session) -> dict:
    now = datetime.now(UTC)
    start_of_day = datetime(now.year, now.month, now.day, tzinfo=UTC)
    latest_risk = (
        db.query(RiskAssessment)
        .order_by(RiskAssessment.created_at.desc(), RiskAssessment.id.desc())
        .first()
    )
    high_risk_users = _high_risk_users(db)
    role_counts = dict(
        db.query(Role.code, func.count(UserRole.id))
        .outerjoin(UserRole, UserRole.role_id == Role.id)
        .group_by(Role.code)
        .all()
    )
    return {
        "generated_at": now,
        "summary": {
            "critical_risks": db.query(RiskAssessment)
            .filter(RiskAssessment.risk_level == "CRITICAL")
            .count(),
            "active_alerts": db.query(Alert).filter(Alert.status != "CLOSED").count(),
            "open_incidents": db.query(Incident)
            .filter(Incident.status.in_(OPEN_INCIDENT_STATUSES))
            .count(),
            "high_risk_users": len(high_risk_users),
            "security_events_today": db.query(SecurityEvent)
            .filter(SecurityEvent.occurred_at >= start_of_day)
            .count(),
            "total_users": db.query(User).count(),
            "locked_accounts": db.query(User).filter(User.is_locked.is_(True)).count(),
        },
        "risk_distribution": _distribution(
            db,
            model=RiskAssessment,
            column=RiskAssessment.risk_level,
            names=RISK_LEVELS,
        ),
        "threat_distribution": _distribution(
            db,
            model=Alert,
            column=Alert.threat_type,
            names=THREAT_TYPES,
        ),
        "activity_trend": _activity_trend(db, now=now),
        "recent_events": _recent_events(db),
        "high_risk_users": high_risk_users,
        "signal_monitor": {
            "ml_score": latest_risk.ml_score if latest_risk else None,
            "anomaly_score": latest_risk.anomaly_score if latest_risk else None,
            "rule_score": latest_risk.rule_score if latest_risk else None,
            "behaviour_score": latest_risk.behaviour_score if latest_risk else None,
            "final_risk": latest_risk.final_risk if latest_risk else None,
            "calculation_mode": (
                latest_risk.calculation_mode if latest_risk else "PRE_ML"
            ),
        },
        "role_distribution": [
            {"name": role, "count": int(role_counts.get(role, 0))}
            for role in ("EMPLOYEE", "SECURITY_ANALYST", "ADMIN", "AUDITOR")
        ],
    }
