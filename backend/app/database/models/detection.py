from __future__ import annotations

from datetime import datetime, time
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Time, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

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


class BehaviourProfile(Base):
    __tablename__ = "behaviour_profiles"
    __table_args__ = (UniqueConstraint("user_id", name="uq_behaviour_profiles_user_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    usual_login_start: Mapped[time | None] = mapped_column(Time, nullable=True)
    usual_login_end: Mapped[time | None] = mapped_column(Time, nullable=True)
    usual_locations: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    average_daily_downloads: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    average_downloads_per_hour: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    common_resources: Mapped[list[Any]] = mapped_column(JSONB, nullable=False, default=list)
    average_request_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"
    __table_args__ = (UniqueConstraint("event_id", name="uq_risk_assessments_event_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("security_events.id", ondelete="CASCADE"), nullable=False)
    ml_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    anomaly_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    rule_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    behaviour_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    final_risk: Mapped[float | None] = mapped_column(Float, nullable=True)
    display_score: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    risk_level: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    completeness: Mapped[str] = mapped_column(String(32), nullable=False, default="PARTIAL")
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
