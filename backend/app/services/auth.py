"""Authentication and session management."""

from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from sqlalchemy.orm import Session, joinedload

from app.core.config import Settings, get_settings
from app.core.exceptions import forbidden, unauthorized
from app.core.security import create_access_token, hash_password, verify_password
from app.core.timeutils import as_utc
from app.database.event_types import (
    ACCOUNT_LOCKED,
    ACCOUNT_UNLOCKED,
    LOGIN_FAILED,
    LOGIN_SUCCESS,
    LOGOUT,
    PASSWORD_CHANGED,
)
from app.database.models import Role, User, UserRole, UserSession
from app.services.audit import write_audit_log
from app.services.events import record_security_event
from app.services.login_context import emit_login_context_events


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def get_user_role_code(user: User) -> str | None:
    if not user.roles:
        return None
    role = user.roles[0].role
    return role.code if role is not None else None


def load_user_by_email(db: Session, email: str) -> User | None:
    return (
        db.query(User)
        .options(joinedload(User.roles).joinedload(UserRole.role))
        .filter(User.email == email.strip().lower())
        .one_or_none()
    )


def load_user_by_id(db: Session, user_id: int) -> User | None:
    return (
        db.query(User)
        .options(joinedload(User.roles).joinedload(UserRole.role))
        .filter(User.id == user_id)
        .one_or_none()
    )


def user_public_dict(user: User) -> dict[str, Any]:
    return {
        "id": user.id,
        "employee_code": user.employee_code,
        "name": user.name,
        "email": user.email,
        "role": get_user_role_code(user),
        "is_active": user.is_active,
        "is_locked": user.is_locked,
    }


def _clear_expired_auth_lock(user: User, now: datetime) -> bool:
    """Return True if lock was cleared because temporary lock expired."""
    if user.is_locked and user.locked_until is not None and as_utc(user.locked_until) <= now:
        user.is_locked = False
        user.locked_until = None
        user.failed_login_count = 0
        return True
    return False


def _is_account_locked(user: User, now: datetime) -> bool:
    _clear_expired_auth_lock(user, now)
    if not user.is_locked:
        return False
    if user.locked_until is None:
        return True  # admin lock
    return as_utc(user.locked_until) > now


def _apply_auth_lock(db: Session, user: User, now: datetime, source_ip: str, settings: Settings) -> None:
    user.is_locked = True
    user.locked_until = now + timedelta(minutes=settings.account_lock_duration_minutes)
    record_security_event(
        db,
        event_type=ACCOUNT_LOCKED,
        occurred_at=now,
        source_ip=source_ip,
        user_id=user.id,
        resource="/login",
        metadata={
            "lock_type": "AUTH_THRESHOLD",
            "threshold": settings.account_lock_threshold,
            "locked_until": user.locked_until.isoformat(),
        },
    )
    write_audit_log(
        db,
        action="ACCOUNT_LOCKED",
        resource_type="user",
        resource_id=str(user.id),
        actor_id=None,
        new_value={"lock_type": "AUTH_THRESHOLD"},
        ip_address=source_ip,
    )


def authenticate_login(
    db: Session,
    *,
    email: str,
    password: str,
    source_ip: str,
    device_id: str | None = None,
    city: str | None = None,
    country: str | None = None,
    location: str | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Perform login using backend-generated timestamps only."""
    cfg = settings or get_settings()
    now = datetime.now(UTC)
    correlation_id = str(uuid4())
    user = load_user_by_email(db, email)

    if user is None:
        # No user enumeration: same public message; no LOGIN_FAILED user_id.
        unauthorized("INVALID_CREDENTIALS", "Invalid email or password.")

    assert user is not None

    if not user.is_active:
        forbidden("ACCOUNT_DISABLED", "This account is disabled.")

    if _is_account_locked(user, now):
        record_security_event(
            db,
            event_type=LOGIN_FAILED,
            occurred_at=now,
            source_ip=source_ip,
            user_id=user.id,
            device_id=device_id,
            city=city,
            country=country,
            location=location or city,
            resource="/login",
            correlation_id=correlation_id,
            metadata={"reason": "ACCOUNT_LOCKED"},
        )
        db.commit()
        unauthorized("ACCOUNT_LOCKED", "This account is locked.")

    if not verify_password(user.password_hash, password):
        user.failed_login_count += 1
        record_security_event(
            db,
            event_type=LOGIN_FAILED,
            occurred_at=now,
            source_ip=source_ip,
            user_id=user.id,
            device_id=device_id,
            city=city,
            country=country,
            location=location or city,
            resource="/login",
            correlation_id=correlation_id,
            metadata={"failed_login_count": user.failed_login_count},
        )
        write_audit_log(
            db,
            action="LOGIN_FAILED",
            resource_type="user",
            resource_id=str(user.id),
            actor_id=user.id,
            ip_address=source_ip,
        )
        if user.failed_login_count >= cfg.account_lock_threshold:
            _apply_auth_lock(db, user, now, source_ip, cfg)
        db.commit()
        unauthorized("INVALID_CREDENTIALS", "Invalid email or password.")

    role = get_user_role_code(user)
    if role is None:
        forbidden("ROLE_MISSING", "User has no assigned role.")

    refresh_token = generate_refresh_token()
    session = UserSession(
        user_id=user.id,
        refresh_token_hash=hash_refresh_token(refresh_token),
        user_agent=None,
        source_ip=source_ip,
        expires_at=now + timedelta(days=cfg.refresh_token_expire_days),
        revoked_at=None,
    )
    db.add(session)
    db.flush()

    user.failed_login_count = 0
    user.is_locked = False
    user.locked_until = None

    parent = record_security_event(
        db,
        event_type=LOGIN_SUCCESS,
        occurred_at=now,
        source_ip=source_ip,
        user_id=user.id,
        device_id=device_id,
        city=city,
        country=country,
        location=location or city,
        resource="/login",
        correlation_id=correlation_id,
        session_id=session.id,
    )
    emit_login_context_events(
        db,
        user_id=user.id,
        occurred_at=now,
        source_ip=source_ip,
        device_id=device_id,
        city=city,
        country=country,
        location=location,
        parent_event_id=parent.event_id,
        correlation_id=correlation_id,
        session_id=session.id,
    )
    write_audit_log(
        db,
        action="LOGIN_SUCCESS",
        resource_type="user",
        resource_id=str(user.id),
        actor_id=user.id,
        ip_address=source_ip,
        new_value={"session_id": session.id},
    )

    access_token, expires_in = create_access_token(
        user_id=user.id,
        role=role,
        session_id=session.id,
        settings=cfg,
    )
    db.commit()
    db.refresh(user)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": expires_in,
        "refresh_token": refresh_token,
        "user": user_public_dict(user),
    }


def refresh_session(
    db: Session,
    *,
    refresh_token: str,
    source_ip: str,
    settings: Settings | None = None,
) -> dict[str, Any]:
    cfg = settings or get_settings()
    now = datetime.now(UTC)
    token_hash = hash_refresh_token(refresh_token)
    session = (
        db.query(UserSession)
        .filter(UserSession.refresh_token_hash == token_hash)
        .one_or_none()
    )
    if session is None:
        unauthorized("INVALID_REFRESH_TOKEN", "Refresh token is invalid.")

    assert session is not None

    if session.revoked_at is not None or as_utc(session.expires_at) <= now:
        session.revoked_at = session.revoked_at or now
        db.commit()
        unauthorized("INVALID_REFRESH_TOKEN", "Refresh token is invalid.")

    user = load_user_by_id(db, session.user_id)
    if user is None or not user.is_active or _is_account_locked(user, now):
        session.revoked_at = now
        db.commit()
        unauthorized("INVALID_REFRESH_TOKEN", "Refresh token is invalid.")

    assert user is not None
    role = get_user_role_code(user)
    if role is None:
        unauthorized("INVALID_REFRESH_TOKEN", "Refresh token is invalid.")

    new_refresh = generate_refresh_token()
    session.refresh_token_hash = hash_refresh_token(new_refresh)
    session.source_ip = source_ip
    session.expires_at = now + timedelta(days=cfg.refresh_token_expire_days)

    access_token, expires_in = create_access_token(
        user_id=user.id,
        role=role,
        session_id=session.id,
        settings=cfg,
    )
    db.commit()
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": expires_in,
        "refresh_token": new_refresh,
        "user": user_public_dict(user),
    }


def logout_session(
    db: Session,
    *,
    user: User,
    refresh_token: str | None,
    session_id: int | None,
    source_ip: str,
) -> None:
    now = datetime.now(UTC)
    session: UserSession | None = None
    if refresh_token:
        token_hash = hash_refresh_token(refresh_token)
        session = (
            db.query(UserSession)
            .filter(
                UserSession.user_id == user.id,
                UserSession.refresh_token_hash == token_hash,
            )
            .one_or_none()
        )
    elif session_id is not None:
        session = (
            db.query(UserSession)
            .filter(UserSession.id == session_id, UserSession.user_id == user.id)
            .one_or_none()
        )

    if session and session.revoked_at is None:
        session.revoked_at = now

    record_security_event(
        db,
        event_type=LOGOUT,
        occurred_at=now,
        source_ip=source_ip,
        user_id=user.id,
        resource="/auth/logout",
        session_id=session.id if session else session_id,
    )
    write_audit_log(
        db,
        action="LOGOUT",
        resource_type="user",
        resource_id=str(user.id),
        actor_id=user.id,
        ip_address=source_ip,
    )
    db.commit()


def logout_all_sessions(db: Session, *, user: User, source_ip: str) -> None:
    now = datetime.now(UTC)
    sessions = (
        db.query(UserSession)
        .filter(UserSession.user_id == user.id, UserSession.revoked_at.is_(None))
        .all()
    )
    for session in sessions:
        session.revoked_at = now

    record_security_event(
        db,
        event_type=LOGOUT,
        occurred_at=now,
        source_ip=source_ip,
        user_id=user.id,
        resource="/auth/logout-all",
        metadata={"scope": "ALL_SESSIONS", "revoked_count": len(sessions)},
    )
    write_audit_log(
        db,
        action="LOGOUT_ALL",
        resource_type="user",
        resource_id=str(user.id),
        actor_id=user.id,
        ip_address=source_ip,
        new_value={"revoked_count": len(sessions)},
    )
    db.commit()


def change_password(
    db: Session,
    *,
    user: User,
    current_password: str,
    new_password: str,
    source_ip: str,
    current_session_id: int | None,
) -> None:
    now = datetime.now(UTC)
    if not verify_password(user.password_hash, current_password):
        unauthorized("INVALID_CREDENTIALS", "Current password is incorrect.")

    user.password_hash = hash_password(new_password)
    sessions = (
        db.query(UserSession)
        .filter(UserSession.user_id == user.id, UserSession.revoked_at.is_(None))
        .all()
    )
    for session in sessions:
        if current_session_id is None or session.id != current_session_id:
            session.revoked_at = now

    record_security_event(
        db,
        event_type=PASSWORD_CHANGED,
        occurred_at=now,
        source_ip=source_ip,
        user_id=user.id,
        resource="/auth/change-password",
        session_id=current_session_id,
    )
    write_audit_log(
        db,
        action="PASSWORD_CHANGED",
        resource_type="user",
        resource_id=str(user.id),
        actor_id=user.id,
        ip_address=source_ip,
    )
    db.commit()


def create_user_account(
    db: Session,
    *,
    actor: User,
    name: str,
    email: str,
    password: str,
    role_code: str,
    employee_code: str,
    source_ip: str,
) -> User:
    from app.core.exceptions import conflict

    existing = load_user_by_email(db, email)
    if existing is not None:
        conflict("EMAIL_EXISTS", "A user with this email already exists.")

    role = db.query(Role).filter(Role.code == role_code).one_or_none()
    if role is None:
        conflict("ROLE_INVALID", "Role does not exist.")

    assert role is not None
    code_taken = db.query(User).filter(User.employee_code == employee_code).one_or_none()
    if code_taken is not None:
        conflict("EMPLOYEE_CODE_EXISTS", "Employee code already exists.")

    user = User(
        employee_code=employee_code,
        name=name,
        email=email.strip().lower(),
        password_hash=hash_password(password),
        is_active=True,
        is_locked=False,
    )
    db.add(user)
    db.flush()
    db.add(UserRole(user_id=user.id, role_id=role.id))
    write_audit_log(
        db,
        action="USER_CREATED",
        resource_type="user",
        resource_id=str(user.id),
        actor_id=actor.id,
        ip_address=source_ip,
        new_value={"email": user.email, "role": role_code, "employee_code": employee_code},
    )
    db.commit()
    loaded = load_user_by_id(db, user.id)
    assert loaded is not None
    return loaded


def admin_lock_user(
    db: Session,
    *,
    actor: User,
    target: User,
    source_ip: str,
) -> User:
    now = datetime.now(UTC)
    target.is_locked = True
    target.locked_until = None
    record_security_event(
        db,
        event_type=ACCOUNT_LOCKED,
        occurred_at=now,
        source_ip=source_ip,
        user_id=target.id,
        resource=f"/users/{target.id}/lock",
        metadata={"lock_type": "ADMIN", "actor_id": actor.id},
    )
    write_audit_log(
        db,
        action="ACCOUNT_LOCKED",
        resource_type="user",
        resource_id=str(target.id),
        actor_id=actor.id,
        ip_address=source_ip,
        new_value={"lock_type": "ADMIN"},
    )
    db.commit()
    return target


def admin_unlock_user(
    db: Session,
    *,
    actor: User,
    target: User,
    source_ip: str,
) -> User:
    now = datetime.now(UTC)
    target.is_locked = False
    target.locked_until = None
    target.failed_login_count = 0
    record_security_event(
        db,
        event_type=ACCOUNT_UNLOCKED,
        occurred_at=now,
        source_ip=source_ip,
        user_id=target.id,
        resource=f"/users/{target.id}/unlock",
        metadata={"actor_id": actor.id},
    )
    write_audit_log(
        db,
        action="ACCOUNT_UNLOCKED",
        resource_type="user",
        resource_id=str(target.id),
        actor_id=actor.id,
        ip_address=source_ip,
    )
    db.commit()
    return target
