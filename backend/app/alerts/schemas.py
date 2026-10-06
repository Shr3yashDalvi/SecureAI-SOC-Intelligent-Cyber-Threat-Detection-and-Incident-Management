from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AlertStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=32)


class AlertSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    alert_code: str
    event_id: int
    risk_assessment_id: int | None
    user_id: int | None
    employee_code: str | None = None
    threat_type: str
    risk_score: int
    severity: str
    status: str
    created_at: datetime
    acknowledged_by: int | None = None
    acknowledged_at: datetime | None = None


class AlertDetail(AlertSummary):
    calculation_mode: str | None = None
    rule_score: float | None = None
    behaviour_score: float | None = None
    ml_score: float | None = None
    anomaly_score: float | None = None
    rf_prediction: str | None = None
    rf_status: str | None = None
    rf_model_version: str | None = None
    if_status: str | None = None
    if_model_version: str | None = None
    raw_anomaly_score: float | None = None
    shap_top_factors: list[dict[str, Any]] = Field(default_factory=list)
    base_risk: float | None = None
    final_risk: float | None = None
    risk_level: str | None = None
    supporting_threats: list[str] = Field(default_factory=list)
    features: dict[str, Any] = Field(default_factory=dict)
    incident_id: int | None = None
    incident_code: str | None = None
