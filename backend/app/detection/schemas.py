"""Feature vector schemas for Phase 5 correlation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any


@dataclass
class FeatureVector:
    failed_logins_5_min: int = 0
    failed_logins_30_min: int = 0
    login_hour: int | None = None
    is_off_hours: int = 0
    is_known_device: int = 0
    is_new_location: int = 0
    has_login_context: int = 0
    downloads_10_min: int = 0
    sensitive_downloads_10_min: int = 0
    admin_access_attempt: int = 0
    restricted_access_attempt: int = 0
    requests_5_min: int = 0
    bytes_transferred: float = 0.0
    downloads_8h: int = 0
    sensitive_downloads_8h: int = 0

    def as_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data.pop("has_login_context", None)
        return data


@dataclass
class RuleEvaluation:
    triggered_threats: dict[str, bool]
    rule_score: int
    results: list[dict[str, Any]]
    successful_login: bool = False


@dataclass
class BehaviourEvaluation:
    behaviour_score: float
    factors: dict[str, Any]


@dataclass
class RiskEvaluation:
    ml_score: float | None
    anomaly_score: float | None
    rule_score: float
    behaviour_score: float
    base_risk: float
    final_risk: float
    risk_level: str
    risk_floor_applied: bool
    risk_floor_reason: str | None
    calculation_mode: str
    weight_profile: dict[str, Any]
    display_score: int
