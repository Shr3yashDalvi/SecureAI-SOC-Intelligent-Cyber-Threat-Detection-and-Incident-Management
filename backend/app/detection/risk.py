"""PRE-ML and FULL hybrid risk with authoritative deterministic floors."""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal

from app.core.config import Settings, get_settings
from app.detection.rules.engine import (
    BRUTE_FORCE,
    MASS_DOWNLOAD,
    POSSIBLE_ACCOUNT_TAKEOVER,
    POSSIBLE_DATA_EXFILTRATION,
    SUSPICIOUS_LOGIN,
    UNAUTHORIZED_ACCESS,
)
from app.detection.schemas import RiskEvaluation


def risk_level_for_score(display_score: int) -> str:
    if display_score <= 25:
        return "SAFE"
    if display_score <= 50:
        return "LOW"
    if display_score <= 75:
        return "MEDIUM"
    if display_score <= 90:
        return "HIGH"
    return "CRITICAL"


def half_up_round(value: float) -> int:
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def highest_risk_floor(triggered: dict[str, bool], settings: Settings | None = None) -> tuple[int | None, str | None]:
    cfg = settings or get_settings()
    floors: list[tuple[int, str]] = []
    if triggered.get(SUSPICIOUS_LOGIN):
        floors.append((cfg.risk_floor_suspicious_login, SUSPICIOUS_LOGIN))
    if triggered.get(UNAUTHORIZED_ACCESS):
        floors.append((cfg.risk_floor_unauthorized_access, UNAUTHORIZED_ACCESS))
    if triggered.get(BRUTE_FORCE):
        floors.append((cfg.risk_floor_brute_force, BRUTE_FORCE))
    if triggered.get(MASS_DOWNLOAD):
        floors.append((cfg.risk_floor_mass_download, MASS_DOWNLOAD))
    if triggered.get(POSSIBLE_DATA_EXFILTRATION):
        floors.append((cfg.risk_floor_exfiltration, POSSIBLE_DATA_EXFILTRATION))
    if triggered.get(POSSIBLE_ACCOUNT_TAKEOVER):
        floors.append((cfg.risk_floor_account_takeover, POSSIBLE_ACCOUNT_TAKEOVER))
    if not floors:
        return None, None
    floors.sort(key=lambda item: item[0], reverse=True)
    return floors[0]


def calculate_pre_ml_risk(
    *,
    rule_score: float,
    behaviour_score: float,
    triggered_threats: dict[str, bool],
    settings: Settings | None = None,
) -> RiskEvaluation:
    cfg = settings or get_settings()
    w_rules = cfg.risk_weight_rules
    w_beh = cfg.risk_weight_behaviour
    available = w_rules + w_beh
    if available <= 0:
        base = 0.0
    else:
        base = (rule_score * w_rules + behaviour_score * w_beh) / available

    floor, floor_reason = highest_risk_floor(triggered_threats, cfg)
    floor_applied = False
    final = base
    if floor is not None and floor > final:
        final = float(floor)
        floor_applied = True

    final = min(100.0, max(0.0, final))
    display = half_up_round(final)
    display = min(100, max(0, display))

    return RiskEvaluation(
        ml_score=None,
        anomaly_score=None,
        rule_score=float(rule_score),
        behaviour_score=float(behaviour_score),
        base_risk=float(base),
        final_risk=float(final),
        risk_level=risk_level_for_score(display),
        risk_floor_applied=floor_applied,
        risk_floor_reason=floor_reason if floor_applied else None,
        calculation_mode="PRE_ML",
        weight_profile={
            "rules": w_rules,
            "behaviour": w_beh,
            "ml": None,
            "anomaly": None,
            "mode": "PRE_ML",
            "available_weight_sum": available,
        },
        display_score=display,
    )


def calculate_full_risk(
    *,
    ml_score: float,
    anomaly_score: float,
    rule_score: float,
    behaviour_score: float,
    triggered_threats: dict[str, bool],
    settings: Settings | None = None,
) -> RiskEvaluation:
    """Fuse two ML signals, rules, and behaviour using the research formula."""
    cfg = settings or get_settings()
    components = {
        "ml": min(100.0, max(0.0, float(ml_score))),
        "anomaly": min(100.0, max(0.0, float(anomaly_score))),
        "rules": min(100.0, max(0.0, float(rule_score))),
        "behaviour": min(100.0, max(0.0, float(behaviour_score))),
    }
    weights = {
        "ml": cfg.risk_weight_ml,
        "anomaly": cfg.risk_weight_anomaly,
        "rules": cfg.risk_weight_rules,
        "behaviour": cfg.risk_weight_behaviour,
    }
    weight_sum = sum(weights.values())
    if not math.isclose(weight_sum, 1.0, rel_tol=0.0, abs_tol=1e-9):
        raise ValueError("FULL risk weights must sum to 1.0")
    base = sum(components[name] * weights[name] for name in components)
    floor, floor_reason = highest_risk_floor(triggered_threats, cfg)
    floor_applied = floor is not None and floor > base
    final = max(base, float(floor)) if floor_applied and floor is not None else base
    final = min(100.0, max(0.0, final))
    display = min(100, max(0, half_up_round(final)))
    return RiskEvaluation(
        ml_score=components["ml"],
        anomaly_score=components["anomaly"],
        rule_score=components["rules"],
        behaviour_score=components["behaviour"],
        base_risk=float(base),
        final_risk=float(final),
        risk_level=risk_level_for_score(display),
        risk_floor_applied=floor_applied,
        risk_floor_reason=floor_reason if floor_applied else None,
        calculation_mode="FULL",
        weight_profile={
            **weights,
            "mode": "FULL",
            "available_weight_sum": weight_sum,
        },
        display_score=display,
    )
