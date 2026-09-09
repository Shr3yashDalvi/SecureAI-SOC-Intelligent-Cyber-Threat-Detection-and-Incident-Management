"""Time-window feature engineering over security_events (Phase 5).

Windows use ``occurred_at`` and are timezone-aware.
Merged evaluation combines auth features from the latest LOGIN_SUCCESS in the
prior 60 minutes with download/admin features at the reference event time so
account-takeover sequences remain coherent.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.core.timeutils import as_utc
from app.database.event_types import (
    ADMIN_ACCESS_ATTEMPT,
    FILE_DOWNLOAD,
    LOGIN_FAILED,
    LOGIN_SUCCESS,
    RESTRICTED_RESOURCE_ACCESS,
    SENSITIVE_FILE_ACCESS,
)
from app.database.models import BehaviourProfile, SecurityEvent, UserDevice
from app.detection.schemas import FeatureVector
from app.services.login_context import is_new_location, is_off_hours

DEFAULT_TZ = ZoneInfo("Asia/Kolkata")

# Events counted toward requests_5_min (security-relevant portal/auth actions).
REQUEST_EVENT_TYPES = (
    LOGIN_SUCCESS,
    LOGIN_FAILED,
    FILE_DOWNLOAD,
    SENSITIVE_FILE_ACCESS,
    ADMIN_ACCESS_ATTEMPT,
    RESTRICTED_RESOURCE_ACCESS,
)

SENSITIVE_LABELS = {"CONFIDENTIAL", "RESTRICTED"}


def _count_events(
    db: Session,
    *,
    user_id: int,
    event_types: tuple[str, ...] | str,
    start: datetime,
    end: datetime,
) -> int:
    types = (event_types,) if isinstance(event_types, str) else event_types
    stmt = (
        select(func.count())
        .select_from(SecurityEvent)
        .where(
            SecurityEvent.user_id == user_id,
            SecurityEvent.event_type.in_(types),
            SecurityEvent.occurred_at >= start,
            SecurityEvent.occurred_at <= end,
        )
    )
    return int(db.execute(stmt).scalar_one())


def _exists_event(
    db: Session,
    *,
    user_id: int,
    event_type: str,
    start: datetime,
    end: datetime,
) -> bool:
    return _count_events(db, user_id=user_id, event_types=event_type, start=start, end=end) > 0


def _sum_download_bytes(db: Session, *, user_id: int, start: datetime, end: datetime) -> float:
    rows = (
        db.query(SecurityEvent)
        .filter(
            SecurityEvent.user_id == user_id,
            SecurityEvent.event_type == FILE_DOWNLOAD,
            SecurityEvent.occurred_at >= start,
            SecurityEvent.occurred_at <= end,
        )
        .all()
    )
    total = 0.0
    for row in rows:
        meta = row.event_metadata or {}
        value = meta.get("file_size_bytes", meta.get("bytes"))
        if isinstance(value, (int, float)):
            total += float(value)
    return total


def _count_sensitive_downloads(
    db: Session,
    *,
    user_id: int,
    start: datetime,
    end: datetime,
) -> int:
    rows = (
        db.query(SecurityEvent)
        .filter(
            SecurityEvent.user_id == user_id,
            SecurityEvent.event_type == FILE_DOWNLOAD,
            SecurityEvent.occurred_at >= start,
            SecurityEvent.occurred_at <= end,
        )
        .all()
    )
    count = 0
    for row in rows:
        meta = row.event_metadata or {}
        label = str(meta.get("sensitivity") or meta.get("classification") or "").upper()
        if label in SENSITIVE_LABELS:
            count += 1
    return count


def _device_known(db: Session, user_id: int, device_id: str | None) -> int:
    if not device_id:
        return 0
    device = (
        db.query(UserDevice)
        .filter(UserDevice.user_id == user_id, UserDevice.device_id == device_id)
        .one_or_none()
    )
    if device is None:
        return 0
    return 1 if device.is_known else 0


def _auth_context_features(
    db: Session,
    *,
    user_id: int,
    auth_event: SecurityEvent,
    profile: BehaviourProfile | None,
) -> FeatureVector:
    occurred = as_utc(auth_event.occurred_at)
    local = occurred.astimezone(DEFAULT_TZ)
    login_hour = local.hour
    off = 0
    if profile and is_off_hours(occurred, profile.usual_login_start, profile.usual_login_end):
        off = 1
    known = _device_known(db, user_id, auth_event.device_id)
    new_loc = 0
    status = is_new_location(
        city=auth_event.city,
        country=auth_event.country,
        location=auth_event.location,
        profile=profile,
    )
    if status is True:
        new_loc = 1
    elif status is False:
        new_loc = 0
    # Enrichment events in the same minute also imply context.
    if _exists_event(
        db,
        user_id=user_id,
        event_type="UNKNOWN_DEVICE_LOGIN",
        start=occurred - timedelta(minutes=1),
        end=occurred + timedelta(minutes=1),
    ):
        known = 0
    if _exists_event(
        db,
        user_id=user_id,
        event_type="NEW_LOCATION_LOGIN",
        start=occurred - timedelta(minutes=1),
        end=occurred + timedelta(minutes=1),
    ):
        new_loc = 1
    if _exists_event(
        db,
        user_id=user_id,
        event_type="OFF_HOURS_LOGIN",
        start=occurred - timedelta(minutes=1),
        end=occurred + timedelta(minutes=1),
    ):
        off = 1

    return FeatureVector(
        login_hour=login_hour,
        is_off_hours=off,
        is_known_device=known,
        is_new_location=new_loc,
        has_login_context=1,
    )


def compute_features_at(
    db: Session,
    *,
    user_id: int,
    reference_time: datetime,
) -> FeatureVector:
    """Backward-looking windows ending at ``reference_time`` (inclusive)."""
    end = as_utc(reference_time)
    profile = db.query(BehaviourProfile).filter(BehaviourProfile.user_id == user_id).one_or_none()

    failed_5 = _count_events(
        db,
        user_id=user_id,
        event_types=LOGIN_FAILED,
        start=end - timedelta(minutes=5),
        end=end,
    )
    failed_30 = _count_events(
        db,
        user_id=user_id,
        event_types=LOGIN_FAILED,
        start=end - timedelta(minutes=30),
        end=end,
    )
    downloads_10 = _count_events(
        db,
        user_id=user_id,
        event_types=FILE_DOWNLOAD,
        start=end - timedelta(minutes=10),
        end=end,
    )
    sensitive_10 = _count_sensitive_downloads(
        db, user_id=user_id, start=end - timedelta(minutes=10), end=end
    )
    downloads_8h = _count_events(
        db,
        user_id=user_id,
        event_types=FILE_DOWNLOAD,
        start=end - timedelta(hours=8),
        end=end,
    )
    sensitive_8h = _count_sensitive_downloads(
        db, user_id=user_id, start=end - timedelta(hours=8), end=end
    )
    admin = 1 if _exists_event(
        db,
        user_id=user_id,
        event_type=ADMIN_ACCESS_ATTEMPT,
        start=end - timedelta(minutes=30),
        end=end,
    ) else 0
    restricted = 1 if _exists_event(
        db,
        user_id=user_id,
        event_type=RESTRICTED_RESOURCE_ACCESS,
        start=end - timedelta(minutes=30),
        end=end,
    ) else 0
    requests_5 = _count_events(
        db,
        user_id=user_id,
        event_types=REQUEST_EVENT_TYPES,
        start=end - timedelta(minutes=5),
        end=end,
    )
    bytes_xfer = _sum_download_bytes(
        db, user_id=user_id, start=end - timedelta(minutes=10), end=end
    )

    # Auth context from latest LOGIN_SUCCESS at or before reference within 60 minutes.
    login = (
        db.query(SecurityEvent)
        .filter(
            SecurityEvent.user_id == user_id,
            SecurityEvent.event_type == LOGIN_SUCCESS,
            SecurityEvent.occurred_at <= end,
            SecurityEvent.occurred_at >= end - timedelta(minutes=60),
        )
        .order_by(SecurityEvent.occurred_at.desc())
        .first()
    )
    auth = FeatureVector()
    if login is not None:
        auth = _auth_context_features(db, user_id=user_id, auth_event=login, profile=profile)
        # Prefer failed-login windows ending at the successful login for ATO coherence.
        login_end = as_utc(login.occurred_at)
        failed_5 = max(
            failed_5,
            _count_events(
                db,
                user_id=user_id,
                event_types=LOGIN_FAILED,
                start=login_end - timedelta(minutes=5),
                end=login_end,
            ),
        )
        failed_30 = max(
            failed_30,
            _count_events(
                db,
                user_id=user_id,
                event_types=LOGIN_FAILED,
                start=login_end - timedelta(minutes=30),
                end=login_end,
            ),
        )

    return FeatureVector(
        failed_logins_5_min=failed_5,
        failed_logins_30_min=failed_30,
        login_hour=auth.login_hour if auth.has_login_context else end.astimezone(DEFAULT_TZ).hour,
        is_off_hours=auth.is_off_hours,
        is_known_device=auth.is_known_device if auth.has_login_context else 1,
        is_new_location=auth.is_new_location,
        has_login_context=auth.has_login_context,
        downloads_10_min=downloads_10,
        sensitive_downloads_10_min=sensitive_10,
        admin_access_attempt=admin,
        restricted_access_attempt=restricted,
        requests_5_min=requests_5,
        bytes_transferred=bytes_xfer,
        downloads_8h=downloads_8h,
        sensitive_downloads_8h=sensitive_8h,
    )


def compute_features_for_event(db: Session, event: SecurityEvent) -> FeatureVector:
    if event.user_id is None:
        return FeatureVector()
    return compute_features_at(db, user_id=event.user_id, reference_time=as_utc(event.occurred_at))
