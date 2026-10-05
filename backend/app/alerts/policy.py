"""Alert policy aligned with Phase 1 alert-design.md."""

from __future__ import annotations

ALERT_LEVELS = frozenset({"HIGH", "CRITICAL"})
INCIDENT_LEVELS = frozenset({"CRITICAL"})
SUSPICIOUS_LEVELS = frozenset({"MEDIUM", "HIGH", "CRITICAL"})

ALERT_STATUSES = ("NEW", "ACKNOWLEDGED", "ESCALATED", "CLOSED")

THREAT_PRIORITY = (
    "POSSIBLE_ACCOUNT_TAKEOVER",
    "POSSIBLE_DATA_EXFILTRATION",
    "MASS_DOWNLOAD",
    "UNAUTHORIZED_ACCESS",
    "BRUTE_FORCE",
    "SUSPICIOUS_LOGIN",
)


def should_create_alert(risk_level: str | None) -> bool:
    return (risk_level or "").upper() in ALERT_LEVELS


def should_create_incident(risk_level: str | None) -> bool:
    return (risk_level or "").upper() in INCIDENT_LEVELS


def should_mark_suspicious(risk_level: str | None) -> bool:
    return (risk_level or "").upper() in SUSPICIOUS_LEVELS


def primary_threat_from_triggered(triggered: dict[str, bool] | None) -> str:
    flags = triggered or {}
    for threat in THREAT_PRIORITY:
        if flags.get(threat):
            return threat
    active = [name for name, on in flags.items() if on]
    if len(active) > 1:
        return "MULTIPLE"
    if len(active) == 1:
        return active[0]
    return "UNKNOWN"


def supporting_threats(triggered: dict[str, bool] | None, primary: str) -> list[str]:
    flags = triggered or {}
    return [name for name in THREAT_PRIORITY if flags.get(name) and name != primary]
