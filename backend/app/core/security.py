"""Password hashing and JWT helpers. Never log passwords or tokens."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import Settings, get_settings

_password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _password_hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def create_access_token(
    *,
    user_id: int,
    role: str,
    session_id: int,
    settings: Settings | None = None,
) -> tuple[str, int]:
    cfg = settings or get_settings()
    expires_minutes = cfg.access_token_expire_minutes
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=expires_minutes)
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "sid": str(session_id),
        "iss": cfg.jwt_issuer,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    token = jwt.encode(payload, cfg.require_jwt_secret(), algorithm=cfg.jwt_algorithm)
    return token, expires_minutes * 60


def decode_access_token(token: str, settings: Settings | None = None) -> dict[str, Any]:
    cfg = settings or get_settings()
    return jwt.decode(
        token,
        cfg.require_jwt_secret(),
        algorithms=[cfg.jwt_algorithm],
        issuer=cfg.jwt_issuer,
        options={"require": ["sub", "exp", "sid", "role"]},
    )
