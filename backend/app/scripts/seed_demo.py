"""DEMO_MODE-only seed helpers for EMP-104 and a demo ADMIN.

Passwords come from environment variables or an interactive prompt.
Never commit plaintext demo passwords.
"""

from __future__ import annotations

import argparse
import getpass
import os
import secrets
import sys
from datetime import time

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import hash_password
from app.database.models import BehaviourProfile, Role, User, UserDevice, UserRole
from app.database.seed import seed_roles
from app.database.session import SessionLocal
from app.services.auth import load_user_by_email


def _resolve_password(env_name: str, prompt_label: str, generate_if_missing: bool) -> str:
    value = os.environ.get(env_name, "").strip()
    if value:
        return value
    if generate_if_missing:
        generated = secrets.token_urlsafe(16)
        print(f"[demo-seed] Generated one-time {prompt_label}: {generated}")
        return generated
    if sys.stdin.isatty():
        return getpass.getpass(f"Enter password for {prompt_label}: ")
    raise SystemExit(
        f"Set {env_name} or run interactively. Refusing to seed without a password."
    )


def seed_emp104(db: Session, password: str) -> User:
    role = db.query(Role).filter(Role.code == "EMPLOYEE").one()
    user = load_user_by_email(db, "emp104@demo.local")
    if user is None:
        user = User(
            employee_code="EMP-104",
            name="Employee 104",
            email="emp104@demo.local",
            password_hash=hash_password(password),
            is_active=True,
            is_locked=False,
        )
        db.add(user)
        db.flush()
        db.add(UserRole(user_id=user.id, role_id=role.id))
    else:
        user.password_hash = hash_password(password)
        user.employee_code = "EMP-104"
        user.is_active = True

    profile = (
        db.query(BehaviourProfile)
        .filter(BehaviourProfile.user_id == user.id)
        .one_or_none()
    )
    if profile is None:
        profile = BehaviourProfile(user_id=user.id)
        db.add(profile)
    profile.usual_login_start = time(9, 0)
    profile.usual_login_end = time(18, 0)
    profile.usual_city = "Pune"
    profile.usual_country = "India"
    profile.usual_locations = ["Pune"]
    profile.average_daily_downloads = 8.0
    profile.average_downloads_per_hour = 1.0
    profile.average_request_rate = 0.0

    device = (
        db.query(UserDevice)
        .filter(UserDevice.user_id == user.id, UserDevice.device_id == "OFFICE-LAPTOP-104")
        .one_or_none()
    )
    if device is None:
        device = UserDevice(
            user_id=user.id,
            device_id="OFFICE-LAPTOP-104",
            label="OFFICE-LAPTOP-104",
            is_known=True,
        )
        db.add(device)
    else:
        device.is_known = True
        device.label = "OFFICE-LAPTOP-104"

    db.commit()
    return user


def seed_demo_admin(db: Session, password: str) -> User:
    role = db.query(Role).filter(Role.code == "ADMIN").one()
    user = load_user_by_email(db, "admin@demo.local")
    if user is None:
        user = User(
            employee_code="ADM-001",
            name="Demo Admin",
            email="admin@demo.local",
            password_hash=hash_password(password),
            is_active=True,
            is_locked=False,
        )
        db.add(user)
        db.flush()
        db.add(UserRole(user_id=user.id, role_id=role.id))
    else:
        user.password_hash = hash_password(password)
        user.is_active = True
    db.commit()
    return user


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed DEMO_MODE research users")
    parser.add_argument("--generate-passwords", action="store_true")
    args = parser.parse_args()

    settings = get_settings()
    if not settings.demo_mode:
        raise SystemExit("Refusing to seed: set DEMO_MODE=true first.")

    db = SessionLocal()
    try:
        seed_roles(db)
        emp_password = _resolve_password(
            "DEMO_EMP104_PASSWORD",
            "EMP-104",
            generate_if_missing=args.generate_passwords,
        )
        admin_password = _resolve_password(
            "DEMO_ADMIN_PASSWORD",
            "demo ADMIN",
            generate_if_missing=args.generate_passwords,
        )
        emp = seed_emp104(db, emp_password)
        admin = seed_demo_admin(db, admin_password)
        print(f"[demo-seed] EMP-104 ready (id={emp.id}, email={emp.email})")
        print(f"[demo-seed] ADMIN ready (id={admin.id}, email={admin.email})")
        print("[demo-seed] Passwords are not written to the database in plaintext.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
