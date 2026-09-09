"""Deterministic threat definitions and rule evaluation (Phase 6)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.event_types import LOGIN_SUCCESS
from app.database.models import SecurityEvent
from app.detection.schemas import FeatureVector, RuleEvaluation

BRUTE_FORCE = "BRUTE_FORCE"
SUSPICIOUS_LOGIN = "SUSPICIOUS_LOGIN"
UNAUTHORIZED_ACCESS = "UNAUTHORIZED_ACCESS"
MASS_DOWNLOAD = "MASS_DOWNLOAD"
POSSIBLE_DATA_EXFILTRATION = "POSSIBLE_DATA_EXFILTRATION"
POSSIBLE_ACCOUNT_TAKEOVER = "POSSIBLE_ACCOUNT_TAKEOVER"

ALL_THREATS = (
    BRUTE_FORCE,
    SUSPICIOUS_LOGIN,
    UNAUTHORIZED_ACCESS,
    MASS_DOWNLOAD,
    POSSIBLE_DATA_EXFILTRATION,
    POSSIBLE_ACCOUNT_TAKEOVER,
)


def _has_successful_login(db: Session, event: SecurityEvent) -> bool:
    if event.event_type == LOGIN_SUCCESS:
        return True
    if event.user_id is None:
        return False
    from datetime import timedelta

    from app.core.timeutils import as_utc

    end = as_utc(event.occurred_at)
    start = end - timedelta(minutes=60)
    return (
        db.query(SecurityEvent)
        .filter(
            SecurityEvent.user_id == event.user_id,
            SecurityEvent.event_type == LOGIN_SUCCESS,
            SecurityEvent.occurred_at >= start,
            SecurityEvent.occurred_at <= end,
        )
        .first()
        is not None
    )


def evaluate_rules(
    db: Session,
    *,
    features: FeatureVector,
    reference_event: SecurityEvent,
    settings: Settings | None = None,
) -> RuleEvaluation:
    cfg = settings or get_settings()
    triggered = {name: False for name in ALL_THREATS}
    results: list[dict] = []

    # BRUTE_FORCE: failed_logins_5_min > threshold (default 10)
    bf = features.failed_logins_5_min > cfg.brute_force_threshold_5_min
    triggered[BRUTE_FORCE] = bf
    results.append(
        {
            "rule_code": "RULE-AUTH-001",
            "threat_type": BRUTE_FORCE,
            "triggered": bf,
            "score_contribution": cfg.rule_contrib_brute_force if bf else 0,
            "severity": "HIGH" if bf else None,
            "details": {
                "failed_logins_5_min": features.failed_logins_5_min,
                "threshold": cfg.brute_force_threshold_5_min,
                "operator": ">",
            },
            "explanation": "Repeated failed authentication in a short window" if bf else None,
        }
    )

    # SUSPICIOUS_LOGIN: at least two of off-hours / unknown device / new location
    indicators = {
        "is_off_hours": features.is_off_hours == 1,
        "unknown_device": features.has_login_context == 1 and features.is_known_device == 0,
        "new_location": features.is_new_location == 1,
    }
    indicator_true = sum(1 for value in indicators.values() if value)
    suspicious = indicator_true >= 2
    triggered[SUSPICIOUS_LOGIN] = suspicious
    sus_contrib = 0
    if suspicious:
        if indicators["is_off_hours"]:
            sus_contrib += cfg.rule_contrib_off_hours
        if indicators["unknown_device"]:
            sus_contrib += cfg.rule_contrib_unknown_device
        if indicators["new_location"]:
            sus_contrib += cfg.rule_contrib_new_location
    results.append(
        {
            "rule_code": "RULE-AUTH-SUSPICIOUS",
            "threat_type": SUSPICIOUS_LOGIN,
            "triggered": suspicious,
            "score_contribution": sus_contrib,
            "severity": "MEDIUM" if suspicious else None,
            "details": {"indicators": indicators, "true_count": indicator_true},
            "explanation": "Multiple suspicious login indicators" if suspicious else None,
        }
    )

    unauthorized = features.admin_access_attempt == 1 or features.restricted_access_attempt == 1
    triggered[UNAUTHORIZED_ACCESS] = unauthorized
    results.append(
        {
            "rule_code": "RULE-ACCESS-001",
            "threat_type": UNAUTHORIZED_ACCESS,
            "triggered": unauthorized,
            "score_contribution": cfg.rule_contrib_unauthorized if unauthorized else 0,
            "severity": "HIGH" if unauthorized else None,
            "details": {
                "admin_access_attempt": features.admin_access_attempt,
                "restricted_access_attempt": features.restricted_access_attempt,
            },
            "explanation": "Admin or restricted resource violation" if unauthorized else None,
        }
    )

    mass = features.downloads_10_min >= cfg.mass_download_threshold_10_min
    triggered[MASS_DOWNLOAD] = mass
    results.append(
        {
            "rule_code": "RULE-FILE-001",
            "threat_type": MASS_DOWNLOAD,
            "triggered": mass,
            "score_contribution": cfg.rule_contrib_mass_download if mass else 0,
            "severity": "HIGH" if mass else None,
            "details": {
                "downloads_10_min": features.downloads_10_min,
                "threshold": cfg.mass_download_threshold_10_min,
            },
            "explanation": "High download volume in a short window" if mass else None,
        }
    )

    exfil = mass and features.sensitive_downloads_10_min >= cfg.sensitive_download_threshold_10_min
    triggered[POSSIBLE_DATA_EXFILTRATION] = exfil
    results.append(
        {
            "rule_code": "RULE-FILE-002",
            "threat_type": POSSIBLE_DATA_EXFILTRATION,
            "triggered": exfil,
            "score_contribution": cfg.rule_contrib_exfiltration if exfil else 0,
            "severity": "CRITICAL" if exfil else None,
            "details": {
                "mass_download": mass,
                "sensitive_downloads_10_min": features.sensitive_downloads_10_min,
                "threshold": cfg.sensitive_download_threshold_10_min,
            },
            "explanation": "Possible sensitive data exfiltration" if exfil else None,
        }
    )

    successful_login = _has_successful_login(db, reference_event)
    post_login_serious = (
        unauthorized
        or mass
        or exfil
        or features.restricted_access_attempt == 1
    )
    ato = (
        bf
        and successful_login
        and suspicious
        and post_login_serious
    )
    triggered[POSSIBLE_ACCOUNT_TAKEOVER] = ato
    results.append(
        {
            "rule_code": "RULE-ATO-001",
            "threat_type": POSSIBLE_ACCOUNT_TAKEOVER,
            "triggered": ato,
            "score_contribution": cfg.rule_contrib_account_takeover if ato else 0,
            "severity": "CRITICAL" if ato else None,
            "details": {
                "brute_force": bf,
                "successful_login": successful_login,
                "suspicious_login": suspicious,
                "post_login_serious": post_login_serious,
            },
            "explanation": "Correlated possible account takeover" if ato else None,
        }
    )

    # Combined score: sum contributions of triggered threats, cap 100.
    # Avoid double-counting ATO package when components already scored: still add ATO contrib then cap.
    score = 0
    for row in results:
        if row["triggered"]:
            score += int(row["score_contribution"])
    score = min(100, score)

    return RuleEvaluation(
        triggered_threats=triggered,
        rule_score=score,
        results=results,
        successful_login=successful_login,
    )
