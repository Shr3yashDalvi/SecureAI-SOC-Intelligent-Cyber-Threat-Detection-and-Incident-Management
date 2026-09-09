"""Event feature snapshots for research-aligned correlation (Phase 5)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class EventFeatureSnapshot(Base):
    """Time-window features for one reference security event.

    Unique on ``reference_event_id`` so pipeline reprocessing is idempotent.
    """

    __tablename__ = "event_feature_snapshots"
    __table_args__ = (
        UniqueConstraint("reference_event_id", name="uq_event_feature_snapshots_reference_event_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    reference_event_id: Mapped[int] = mapped_column(
        ForeignKey("security_events.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reference_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)

    failed_logins_5_min: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_logins_30_min: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    login_hour: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_off_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_known_device: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_new_location: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    downloads_10_min: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    sensitive_downloads_10_min: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    admin_access_attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    restricted_access_attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    requests_5_min: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    bytes_transferred: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    downloads_8h: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    sensitive_downloads_8h: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
