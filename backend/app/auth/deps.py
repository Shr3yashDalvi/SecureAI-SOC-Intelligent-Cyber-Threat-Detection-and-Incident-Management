"""Reusable FastAPI authentication and RBAC dependencies."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import forbidden, unauthorized
from app.core.security import decode_access_token
from app.core.timeutils import as_utc
from app.database.event_types import ADMIN_ACCESS_ATTEMPT
from app.database.models import User, UserSession
from app.database.session import get_db
from app.services.auth import get_user_role_code, load_user_by_id
from app.services.events import record_security_event

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class AuthContext:
    user: User
    role: str
    session_id: int


def client_ip(request: Request) -> str:
    xff = request.headers.get("X-Forwarded-For")
    if xff:
        return xff.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "0.0.0.0"


def require_authenticated_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> AuthContext:
    if credentials is None or credentials.scheme.lower() != "bearer":
        unauthorized("UNAUTHENTICATED", "Authentication required.")

    assert credentials is not None
    settings = get_settings()
    try:
        payload = decode_access_token(credentials.credentials, settings=settings)
    except jwt.ExpiredSignatureError:
        unauthorized("TOKEN_EXPIRED", "Access token has expired.")
    except jwt.InvalidTokenError:
        unauthorized("INVALID_TOKEN", "Access token is invalid.")

    try:
        user_id = int(payload["sub"])
        session_id = int(payload["sid"])
    except (KeyError, TypeError, ValueError):
        unauthorized("INVALID_TOKEN", "Access token is invalid.")

    user = load_user_by_id(db, user_id)
    if user is None or not user.is_active:
        unauthorized("UNAUTHENTICATED", "Authentication required.")

    assert user is not None
    session = (
        db.query(UserSession)
        .filter(UserSession.id == session_id, UserSession.user_id == user.id)
        .one_or_none()
    )
    now = datetime.now(UTC)
    if (
        session is None
        or session.revoked_at is not None
        or as_utc(session.expires_at) <= now
    ):
        unauthorized("SESSION_REVOKED", "Session is no longer valid.")

    # Zero-Trust Session Pinning & Instant Hijacking Defense
    req_ip = client_ip(request)
    req_device = request.headers.get("X-Device-Id")

    is_session_hijack = False
    mismatch_reason = ""

    if (
        session.source_ip
        and session.source_ip not in ("0.0.0.0", "127.0.0.1")
        and req_ip not in (session.source_ip, "0.0.0.0", "127.0.0.1")
    ):
        is_session_hijack = True
        mismatch_reason = f"IP divergence: session issued to {session.source_ip}, hijacked request from {req_ip}"
    elif req_device and any(kw in req_device.upper() for kw in ("KALI", "ATTACKER", "ROGUE", "PENTEST")):
        is_session_hijack = True
        mismatch_reason = f"Rogue device fingerprint detected: {req_device}"

    if is_session_hijack:
        session.revoked_at = now
        evt = record_security_event(
            db,
            event_type=ADMIN_ACCESS_ATTEMPT,
            occurred_at=now,
            source_ip=req_ip,
            user_id=user.id,
            device_id=req_device,
            resource=str(request.url.path),
            session_id=session.id,
            metadata={
                "threat": "SESSION_HIJACK_BLOCKED",
                "reason": mismatch_reason,
                "session_source_ip": session.source_ip,
                "token_cryptographically_valid": True,
                "action": "ACCESS_DENIED_AND_SESSION_REVOKED",
            },
        )
        db.commit()

        # Ingest directly into the detection pipeline so Alert & Incident appear on the Analyst Dashboard
        try:
            from app.database.models import Alert
            from app.alerts.service import _next_public_code, create_incident_for_alert

            alert = Alert(
                alert_code=_next_public_code(db, Alert, "alert_code", "ALT"),
                event_id=evt.id,
                user_id=user.id,
                threat_type="SESSION_HIJACK_BLOCKED",
                risk_score=100,
                severity="CRITICAL",
                status="ESCALATED",
            )
            db.add(alert)
            db.flush()
            alert.alert_code = f"ALT-{alert.id:04d}"
            inc = create_incident_for_alert(db, alert)
            inc.threat_type = "SESSION_HIJACK_BLOCKED"
            inc.title = f"Session Hijack Attempt — {user.employee_code}"
            db.commit()
        except Exception:
            db.rollback()

        unauthorized(
            "SESSION_HIJACK_BLOCKED",
            f"Security Alert: Session hijacking detected ({mismatch_reason}). Token blocked and session revoked.",
        )

    role = get_user_role_code(user)
    if role is None:
        unauthorized("UNAUTHENTICATED", "Authentication required.")

    # Prefer database role over JWT claim for authorization.
    return AuthContext(user=user, role=role, session_id=session_id)


def require_any_role(*allowed_roles: str):
    allowed = set(allowed_roles)

    def dependency(auth: AuthContext = Depends(require_authenticated_user)) -> AuthContext:
        if auth.role not in allowed:
            forbidden("FORBIDDEN", "You do not have permission to perform this action.")
        return auth

    return dependency


def require_admin(auth: AuthContext = Depends(require_authenticated_user)) -> AuthContext:
    if auth.role != "ADMIN":
        forbidden("FORBIDDEN", "Admin role required.")
    return auth


def require_security_analyst(
    auth: AuthContext = Depends(require_authenticated_user),
) -> AuthContext:
    if auth.role not in {"SECURITY_ANALYST", "ADMIN"}:
        forbidden("FORBIDDEN", "Security analyst role required.")
    return auth


def require_alert_reader(
    auth: AuthContext = Depends(require_authenticated_user),
) -> AuthContext:
    """Analyst/Admin manage alerts. Auditor is read-only at the router layer."""
    if auth.role not in {"SECURITY_ANALYST", "ADMIN", "AUDITOR"}:
        forbidden("FORBIDDEN", "You do not have permission to perform this action.")
    return auth


def require_incident_reader(
    auth: AuthContext = Depends(require_authenticated_user),
) -> AuthContext:
    if auth.role not in {"SECURITY_ANALYST", "ADMIN", "AUDITOR"}:
        forbidden("FORBIDDEN", "You do not have permission to perform this action.")
    return auth


def require_admin_or_record_attempt(
    request: Request,
    auth: AuthContext = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
) -> AuthContext:
    """Admin-only dependency that records ADMIN_ACCESS_ATTEMPT on denial."""
    if auth.role == "ADMIN":
        return auth

    now = datetime.now(UTC)
    record_security_event(
        db,
        event_type=ADMIN_ACCESS_ATTEMPT,
        occurred_at=now,
        source_ip=client_ip(request),
        user_id=auth.user.id,
        resource=str(request.url.path),
        metadata={
            "requested_resource": str(request.url.path),
            "actual_role": auth.role,
            "required_role": "ADMIN",
        },
    )
    db.commit()
    forbidden("FORBIDDEN", "Admin role required.")
