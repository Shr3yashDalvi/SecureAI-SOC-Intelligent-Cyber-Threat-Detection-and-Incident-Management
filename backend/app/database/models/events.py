from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym

from app.database.base import Base


class SecurityEvent(Base):
    """Canonical security event store.

    Phase 1 API field ``timestamp`` maps to column ``occurred_at``.
    ``received_at`` is when the backend accepted the event.
    Controlled DEMO_MODE scenarios may set ``occurred_at`` to a simulated
    historical time (for example 03:00) without client spoofing in normal mode.
    """

    __tablename__ = "security_events"
    __table_args__ = (UniqueConstraint("event_id", name="uq_security_events_event_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    event_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    source_ip: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    device_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    location: Mapped[str | None] = mapped_column(String(128), nullable=True)
    city: Mapped[str | None] = mapped_column(String(128), nullable=True)
    country: Mapped[str | None] = mapped_column(String(128), nullable=True)
    resource: Mapped[str | None] = mapped_column(String(512), nullable=True)
    event_metadata: Mapped[dict[str, Any]] = mapped_column("metadata", JSONB, nullable=False, default=dict)
    is_suspicious: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    processing_status: Mapped[str] = mapped_column(String(32), nullable=False, default="STORED")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Phase 1 envelope compatibility alias.
    timestamp = synonym("occurred_at")

    risk_assessment = relationship("RiskAssessment", back_populates="event", uselist=False)
    alerts = relationship("Alert", back_populates="event")
    rule_results = relationship("RuleResult", back_populates="event", cascade="all, delete-orphan")
    ml_prediction = relationship("MLPrediction", back_populates="event", uselist=False)
    anomaly_result = relationship("AnomalyResult", back_populates="event", uselist=False)
