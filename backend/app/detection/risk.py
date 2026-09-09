"""PRE-ML risk calculation with research risk floors (Phase 7).

ml_score and anomaly_score remain NULL until ML phases.
"""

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
