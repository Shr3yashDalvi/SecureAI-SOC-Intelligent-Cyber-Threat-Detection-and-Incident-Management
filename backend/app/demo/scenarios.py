"""Reusable EMP-104 research sequences. Not a second seed system."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.database.event_types import (
    ADMIN_ACCESS_ATTEMPT,
    FILE_DOWNLOAD,
    LOGIN_FAILED,
    LOGIN_SUCCESS,
    NEW_LOCATION_LOGIN,
    OFF_HOURS_LOGIN,
    UNKNOWN_DEVICE_LOGIN,
)
from app.database.models import SecurityEvent
from app.services.events import record_security_event

IST = ZoneInfo("Asia/Kolkata")
UNKNOWN_DEVICE = "UNKNOWN-LAPTOP-991"
TRUSTED_DEVICE = "OFFICE-LAPTOP-104"


def record_demo_event(
    db: Session,
    *,
    user_id: int,
    event_type: str,
    occurred_at: datetime,
    device_id: str | None = None,
    city: str | None = None,
    country: str | None = None,
    location: str | None = None,
    metadata: dict | None = None,
    resource: str = "/test",
) -> SecurityEvent:
    return record_security_event(
        db,
        event_type=event_type,
        occurred_at=occurred_at,
        source_ip="203.0.113.10",
        user_id=user_id,
        device_id=device_id,
        city=city,
        country=country,
        location=location or city,
        resource=resource,
        metadata=metadata or {},
    )


def seed_account_takeover_events(db: Session, user_id: int) -> SecurityEvent:
    """18 failed logins, 03:00 success, unknown device, new location, admin, 650 downloads."""
    login_at = datetime(2026, 8, 18, 3, 0, tzinfo=IST).astimezone(UTC)
    for i in range(18):
        record_demo_event(
            db,
            user_id=user_id,
            event_type=LOGIN_FAILED,
            occurred_at=login_at - timedelta(seconds=15 + i * 15),
        )
    record_demo_event(
        db,
        user_id=user_id,
        event_type=LOGIN_SUCCESS,
        occurred_at=login_at,
        device_id=UNKNOWN_DEVICE,
        city="Mumbai",
        country="India",
        location="Mumbai",
    )
    for event_type in (UNKNOWN_DEVICE_LOGIN, OFF_HOURS_LOGIN, NEW_LOCATION_LOGIN):
        record_demo_event(
            db,
            user_id=user_id,
            event_type=event_type,
            occurred_at=login_at,
            device_id=UNKNOWN_DEVICE,
            city="Mumbai",
        )
    record_demo_event(
        db,
        user_id=user_id,
        event_type=ADMIN_ACCESS_ATTEMPT,
        occurred_at=login_at + timedelta(minutes=2),
        resource="/admin",
    )
    anchor = None
    for i in range(650):
        anchor = record_demo_event(
            db,
            user_id=user_id,
            event_type=FILE_DOWNLOAD,
            occurred_at=login_at + timedelta(minutes=3, seconds=i % 600),
            metadata={
                "sensitivity": "CONFIDENTIAL",
                "file_size_bytes": 2048,
                "file_name": f"f-{i}.pdf",
            },
        )
    assert anchor is not None
    return anchor


def seed_low_and_slow_events(db: Session, user_id: int) -> tuple[SecurityEvent, int]:
    """144 INTERNAL downloads over 8 hours, max 4 per 10 minutes."""
    start = datetime(2026, 9, 9, 9, 0, tzinfo=IST).astimezone(UTC)
    total = 0
    last_download = None
    for hour in range(8):
        for n in range(18):
            last_download = record_demo_event(
                db,
                user_id=user_id,
                event_type=FILE_DOWNLOAD,
                occurred_at=start + timedelta(hours=hour, minutes=n * 3),
                device_id=TRUSTED_DEVICE,
                city="Pune",
                metadata={"sensitivity": "INTERNAL", "file_size_bytes": 500},
            )
            total += 1
    record_demo_event(
        db,
        user_id=user_id,
        event_type=LOGIN_SUCCESS,
        occurred_at=start,
        device_id=TRUSTED_DEVICE,
        city="Pune",
        country="India",
    )
    assert last_download is not None
    return last_download, total
