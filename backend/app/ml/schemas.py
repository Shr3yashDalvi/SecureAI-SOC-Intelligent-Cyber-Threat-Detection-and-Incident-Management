from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ShapFactor:
    feature: str
    value: float
    contribution: float
    direction: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "feature": self.feature,
            "value": self.value,
            "contribution": self.contribution,
            "direction": self.direction,
        }


@dataclass
class RandomForestResult:
    status: str
    prediction: str | None = None
    attack_probability: float | None = None
    ml_score: float | None = None
    model_version: str | None = None
    explanation: list[ShapFactor] = field(default_factory=list)
    error: str | None = None


@dataclass
class IsolationForestResult:
    status: str
    is_anomaly: bool | None = None
    raw_anomaly_score: float | None = None
    normalized_anomaly_risk: float | None = None
    model_version: str | None = None
    error: str | None = None


@dataclass
class MLInferenceResult:
    random_forest: RandomForestResult
    isolation_forest: IsolationForestResult

    @property
    def full_available(self) -> bool:
        return (
            self.random_forest.status == "OK"
            and self.random_forest.ml_score is not None
            and self.isolation_forest.status == "OK"
            and self.isolation_forest.normalized_anomaly_risk is not None
        )
