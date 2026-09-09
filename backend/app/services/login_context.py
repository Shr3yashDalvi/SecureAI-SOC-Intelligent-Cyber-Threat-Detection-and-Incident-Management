"""Login context enrichment: device, location, and working hours."""

from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.database.event_types import (
    DEVICE_SEEN,
    NEW_LOCATION_LOGIN,
    NORMAL_LOCATION_LOGIN,
    OFF_HOURS_LOGIN,
    UNKNOWN_DEVICE_LOGIN,
)
from app.database.models import BehaviourProfile, UserDevice
from app.services.events import record_security_event

DEFAULT_TZ = ZoneInfo("Asia/Kolkata")


def _local_time(occurred_at: datetime) -> time:
    if occurred_at.tzinfo is None:
        raise ValueError("occurred_at must be timezone-aware")
    return occurred_at.astimezone(DEFAULT_TZ).time()


def is_off_hours(
    occurred_at: datetime,
    usual_start: time | None,
    usual_end: time | None,
) -> bool:
    if usual_start is None or usual_end is None:
        return False
    local = _local_time(occurred_at)
    if usual_start <= usual_end:
        return not (usual_start <= local < usual_end)
    # Overnight windows (not used by EMP-104, but keep correct).
    return usual_end <= local < usual_start


def is_new_location(
    *,
    city: str | None,
    country: str | None,
    location: str | None,
    profile: BehaviourProfile | None,
) -> bool | None:
    """Return True if new, False if normal, None if insufficient data."""
    if profile is None:
        return None
    usual_city = (profile.usual_city or "").strip().casefold()
    usual_country = (profile.usual_country or "").strip().casefold()
    provided_city = (city or "").strip().casefold()
    provided_country = (country or "").strip().casefold()
    provided_location = (location or "").strip().casefold()

    if not provided_city and not provided_location and not provided_country:
        return None

    if usual_city and provided_city:
        return provided_city != usual_city
    if usual_city and provided_location:
        return provided_location != usual_city
    if usual_country and provided_country and not provided_city and not provided_location:
        return provided_country != usual_country
    return None


def upsert_device_seen(
    db: Session,
    *,
    user_id: int,
    device_id: str,
    occurred_at: datetime,
) -> UserDevice:
    device = (
        db.query(UserDevice)
        .filter(UserDevice.user_id == user_id, UserDevice.device_id == device_id)
        .one_or_none()
    )
    if device is None:
        device = UserDevice(
            user_id=user_id,
            device_id=device_id,
            label=device_id,
            first_seen_at=occurred_at,
            last_seen_at=occurred_at,
            is_known=False,
        )
        db.add(device)
    else:
        device.last_seen_at = occurred_at
    db.flush()
    return device


def emit_login_context_events(
    db: Session,
    *,
    user_id: int,
    occurred_at: datetime,
    source_ip: str,
    device_id: str | None,
    city: str | None,
    country: str | None,
    location: str | None,
    parent_event_id: str,
    correlation_id: str,
    session_id: int | None,
) -> list[str]:
    """Create enrichment events correlated to a LOGIN_SUCCESS parent."""
    created: list[str] = []
    profile = (
        db.query(BehaviourProfile)
        .filter(BehaviourProfile.user_id == user_id)
        .one_or_none()
    )
    coarse_location = location or city

    if device_id:
        device = upsert_device_seen(
            db,
            user_id=user_id,
            device_id=device_id,
            occurred_at=occurred_at,
        )
        record_security_event(
            db,
            event_type=DEVICE_SEEN,
            occurred_at=occurred_at,
            source_ip=source_ip,
            user_id=user_id,
            device_id=device_id,
            location=coarse_location,
            city=city,
            country=country,
            resource="/login",
            parent_event_id=parent_event_id,
            correlation_id=correlation_id,
            session_id=session_id,
            metadata={"is_known": device.is_known},
        )
        created.append(DEVICE_SEEN)
        if not device.is_known:
            record_security_event(
                db,
                event_type=UNKNOWN_DEVICE_LOGIN,
                occurred_at=occurred_at,
                source_ip=source_ip,
                user_id=user_id,
                device_id=device_id,
                location=coarse_location,
                city=city,
                country=country,
                resource="/login",
                parent_event_id=parent_event_id,
                correlation_id=correlation_id,
                session_id=session_id,
            )
            created.append(UNKNOWN_DEVICE_LOGIN)

    if profile and is_off_hours(occurred_at, profile.usual_login_start, profile.usual_login_end):
        record_security_event(
            db,
            event_type=OFF_HOURS_LOGIN,
            occurred_at=occurred_at,
            source_ip=source_ip,
            user_id=user_id,
            device_id=device_id,
            location=coarse_location,
            city=city,
            country=country,
            resource="/login",
            parent_event_id=parent_event_id,
            correlation_id=correlation_id,
            session_id=session_id,
            metadata={
                "usual_login_start": str(profile.usual_login_start),
                "usual_login_end": str(profile.usual_login_end),
            },
        )
        created.append(OFF_HOURS_LOGIN)

    location_status = is_new_location(
        city=city,
        country=country,
        location=location,
        profile=profile,
    )
    if location_status is True:
        record_security_event(
            db,
            event_type=NEW_LOCATION_LOGIN,
            occurred_at=occurred_at,
            source_ip=source_ip,
            user_id=user_id,
            device_id=device_id,
            location=coarse_location,
            city=city,
            country=country,
            resource="/login",
            parent_event_id=parent_event_id,
            correlation_id=correlation_id,
            session_id=session_id,
        )
        created.append(NEW_LOCATION_LOGIN)
    elif location_status is False:
        record_security_event(
            db,
            event_type=NORMAL_LOCATION_LOGIN,
            occurred_at=occurred_at,
            source_ip=source_ip,
            user_id=user_id,
            device_id=device_id,
            location=coarse_location,
            city=city,
            country=country,
            resource="/login",
            parent_event_id=parent_event_id,
            correlation_id=correlation_id,
            session_id=session_id,
        )
        created.append(NORMAL_LOCATION_LOGIN)

    return created
