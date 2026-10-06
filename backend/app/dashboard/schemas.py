from datetime import datetime

from pydantic import BaseModel, Field


class DashboardSummary(BaseModel):
    critical_risks: int
    active_alerts: int
    open_incidents: int
    high_risk_users: int
    security_events_today: int
    total_users: int
    locked_accounts: int


class DistributionItem(BaseModel):
    name: str
    count: int


class ActivityTrendItem(BaseModel):
    date: str
    event_count: int
    high_risk_count: int


class RecentSecurityEvent(BaseModel):
    id: int
    event_id: str
    occurred_at: datetime
    event_type: str
    employee_code: str | None
    resource: str | None
    is_suspicious: bool


class HighRiskUser(BaseModel):
    user_id: int
    employee_code: str
    risk_score: int
    risk_level: str
    primary_threat: str
    active_alerts: int
    open_incidents: int


class SignalMonitor(BaseModel):
    ml_score: float | None = None
    anomaly_score: float | None = None
    rule_score: float | None = None
    behaviour_score: float | None = None
    final_risk: float | None = None
    calculation_mode: str = "PRE_ML"


class DashboardOverview(BaseModel):
    generated_at: datetime
    summary: DashboardSummary
    risk_distribution: list[DistributionItem] = Field(default_factory=list)
    threat_distribution: list[DistributionItem] = Field(default_factory=list)
    activity_trend: list[ActivityTrendItem] = Field(default_factory=list)
    recent_events: list[RecentSecurityEvent] = Field(default_factory=list)
    high_risk_users: list[HighRiskUser] = Field(default_factory=list)
    signal_monitor: SignalMonitor
    role_distribution: list[DistributionItem] = Field(default_factory=list)
