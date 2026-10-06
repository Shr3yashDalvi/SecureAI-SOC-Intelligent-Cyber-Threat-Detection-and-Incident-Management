from __future__ import annotations

from datetime import datetime, time
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, Time, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym

from app.database.base import Base


class DetectionRule(Base):
    __tablename__ = "detection_rules"
    __table_args__ = (UniqueConstraint("rule_code", name="uq_detection_rules_rule_code"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rule_code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    threshold_json: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    window_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    contribution_score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)
    threat_type: Mapped[str] = mapped_column(String(64), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    updated_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    results = relationship("RuleResult", back_populates="rule")


class RuleResult(Base):
    """Stored rule evaluation result. Detection engine is not implemented in Phase 2."""

    __tablename__ = "rule_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("security_events.id", ondelete="CASCADE"), nullable=False, index=True)
    rule_id: Mapped[int | None] = mapped_column(ForeignKey("detection_rules.id", ondelete="SET NULL"), nullable=True, index=True)
    rule_code: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    triggered: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    score_contribution: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    severity: Mapped[str | None] = mapped_column(String(32), nullable=True)
    details: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    event = relationship("SecurityEvent", back_populates="rule_results")
    rule = relationship("DetectionRule", back_populates="results")


class MLPrediction(Base):
    """Random Forest prediction and compact SHAP explanation."""

    __tablename__ = "ml_predictions"
    __table_args__ = (UniqueConstraint("event_id", name="uq_ml_predictions_event_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("security_events.id", ondelete="CASCADE"), nullable=False)
    model_version_id: Mapped[int | None] = mapped_column(ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True)
    prediction: Mapped[str | None] = mapped_column(String(64), nullable=True)
    attack_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    ml_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="UNAVAILABLE")
    explanation: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    event = relationship("SecurityEvent", back_populates="ml_prediction")


class AnomalyResult(Base):
    """Isolation Forest output storage.

    ``normalized_anomaly_risk`` is a 0–100 anomaly risk, not attack probability.
    """

    __tablename__ = "anomaly_results"
    __table_args__ = (UniqueConstraint("event_id", name="uq_anomaly_results_event_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("security_events.id", ondelete="CASCADE"), nullable=False)
    model_version_id: Mapped[int | None] = mapped_column(ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True)
    is_anomaly: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    raw_anomaly_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    normalized_anomaly_risk: Mapped[float | None] = mapped_column(Float, nullable=True)
    model_version: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="UNAVAILABLE")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    event = relationship("SecurityEvent", back_populates="anomaly_result")


class BehaviourProfile(Base):
    """User baseline for EMP-104-style research simulation. No scoring in Phase 2."""

    __tablename__ = "behaviour_profiles"
    __table_args__ = (UniqueConstraint("user_id", name="uq_behaviour_profiles_user_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    usual_login_start: Mapped[time | None] = mapped_column(Time, nullable=True)
    usual_login_end: Mapped[time | None] = mapped_column(Time, nullable=True)
    usual_city: Mapped[str | None] = mapped_column(String(128), nullable=True)
    usual_country: Mapped[str | None] = mapped_column(String(128), nullable=True)
    usual_locations: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    average_daily_downloads: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    average_downloads_per_hour: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    common_resources: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    average_request_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Research prompt naming alias.
    average_hourly_downloads = synonym("average_downloads_per_hour")


class RiskAssessment(Base):
    """PRE-ML or FULL hybrid risk storage."""

    __tablename__ = "risk_assessments"
    __table_args__ = (UniqueConstraint("event_id", name="uq_risk_assessments_event_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("security_events.id", ondelete="CASCADE"), nullable=False)
    ml_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    anomaly_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    rule_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    behaviour_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    base_risk: Mapped[float | None] = mapped_column(Float, nullable=True)
    final_risk: Mapped[float | None] = mapped_column(Float, nullable=True)
    display_score: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    risk_level: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    risk_floor_applied: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    risk_floor_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    completeness: Mapped[str] = mapped_column(String(32), nullable=False, default="PARTIAL")
    calculation_mode: Mapped[str] = mapped_column(String(32), nullable=False, default="PRE_ML")
    rf_model_version: Mapped[str | None] = mapped_column(String(128), nullable=True)
    if_model_version: Mapped[str | None] = mapped_column(String(128), nullable=True)
    weight_profile: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    event = relationship("SecurityEvent", back_populates="risk_assessment")
    alerts = relationship("Alert", back_populates="risk_assessment")


class ModelVersion(Base):
    __tablename__ = "model_versions"
    __table_args__ = (UniqueConstraint("name", name="uq_model_versions_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    model_type: Mapped[str] = mapped_column(String(64), nullable=False)
    artifact_path: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    model_metadata: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, nullable=False, default=dict)


class AnalystFeedback(Base):
    """Analyst labels for later threshold/weight tuning. No workflow in Phase 2."""

    __tablename__ = "analyst_feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    incident_id: Mapped[int] = mapped_column(ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    analyst_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    label: Mapped[str] = mapped_column(String(32), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
