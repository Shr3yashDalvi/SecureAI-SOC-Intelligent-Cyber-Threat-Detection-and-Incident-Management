"""Security event recording for authentication and access control."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy.orm import Session

from app.database.models import SecurityEvent


def new_event_id() -> str:
    return f"EVT-{uuid4().hex[:12].upper()}"


def record_security_event(
    db: Session,
    *,
    event_type: str,
    occurred_at: datetime,
    source_ip: str,
    user_id: int | None = None,
    device_id: str | None = None,
    location: str | None = None,
    city: str | None = None,
    country: str | None = None,
    resource: str | None = None,
    metadata: dict[str, Any] | None = None,
    parent_event_id: str | None = None,
    correlation_id: str | None = None,
    session_id: int | None = None,
) -> SecurityEvent:
    meta = dict(metadata or {})
    if parent_event_id:
        meta["parent_event_id"] = parent_event_id
    if correlation_id:
        meta["correlation_id"] = correlation_id
    if session_id is not None:
        meta["session_id"] = session_id

    event = SecurityEvent(
        event_id=new_event_id(),
        user_id=user_id,
        event_type=event_type,
        occurred_at=occurred_at,
        source_ip=source_ip,
        device_id=device_id,
        location=location,
        city=city,
        country=country,
        resource=resource,
        event_metadata=meta,
        processing_status="STORED",
    )
    db.add(event)
    db.flush()
    return event
