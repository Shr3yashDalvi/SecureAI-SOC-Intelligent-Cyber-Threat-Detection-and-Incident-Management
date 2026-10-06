from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class IncidentAssignRequest(BaseModel):
    assigned_to: int


class IncidentNoteRequest(BaseModel):
    body: str = Field(min_length=1, max_length=8000)


class IncidentActionRequest(BaseModel):
    action_type: str = Field(min_length=1, max_length=64)
    details: dict[str, Any] = Field(default_factory=dict)
    approve: bool = False
    simulate: bool = True


class IncidentStatusRequest(BaseModel):
    status: str = Field(min_length=1, max_length=64)


class IncidentNoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    author_id: int
    body: str
    created_at: datetime


class IncidentActionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    action_type: str
    status: str
    recommended_by: int
    approved_by: int | None
    details: dict[str, Any]
    created_at: datetime
    executed_at: datetime | None


class TimelineItem(BaseModel):
    kind: str
    occurred_at: datetime | None = None
    label: str
    event_type: str | None = None
    count: int | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class IncidentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_code: str
    alert_id: int
    title: str
    description: str | None
    threat_type: str
    severity: str
    risk_score: int
    assigned_to: int | None
    assigned_employee_code: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    employee_code: str | None = None


class IncidentDetail(IncidentSummary):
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
    triggered_rules: list[dict[str, Any]] = Field(default_factory=list)
    timeline: list[TimelineItem] = Field(default_factory=list)
    notes: list[IncidentNoteOut] = Field(default_factory=list)
    actions: list[IncidentActionOut] = Field(default_factory=list)
    alert_code: str | None = None
    alert_status: str | None = None
