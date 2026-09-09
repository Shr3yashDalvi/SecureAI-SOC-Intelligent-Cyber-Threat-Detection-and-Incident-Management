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
from app.database.models import BehaviourProfile, CompanyFile, Role, User, UserDevice, UserRole
from app.database.seed import seed_roles
from app.database.session import SessionLocal
from app.files.service import demo_storage_root
from app.services.auth import load_user_by_email


DEMO_FILES = [
    ("company-handbook.pdf", "Company handbook for all staff", "PUBLIC"),
    ("employee-policy.pdf", "Employee workplace policy", "INTERNAL"),
    ("financial-report-q3.pdf", "Quarterly financial report", "CONFIDENTIAL"),
    ("security-incident-report.pdf", "Internal security incident notes", "CONFIDENTIAL"),
    ("admin-user-export.csv", "Administrative user export", "RESTRICTED"),
    ("executive-payroll.xlsx", "Executive payroll workbook", "RESTRICTED"),
]


def seed_demo_files(db: Session, uploaded_by: int | None) -> int:
    """Create harmless demo file metadata and placeholder bytes. No confidential real data."""
    root = demo_storage_root()
    created = 0
    for name, description, classification in DEMO_FILES:
        existing = db.query(CompanyFile).filter(CompanyFile.name == name).one_or_none()
        path = root / name
        payload = (
            f"SecureAI SOC demo placeholder\n"
            f"filename={name}\n"
            f"sensitivity={classification}\n"
            f"Not real company data.\n"
        ).encode("utf-8")
        path.write_bytes(payload)
        if existing is None:
            db.add(
                CompanyFile(
                    name=name,
                    description=description,
                    storage_path=name,
                    classification=classification,
                    byte_size=len(payload),
                    created_by=uploaded_by,
                )
            )
            created += 1
        else:
            existing.description = description
            existing.classification = classification
            existing.storage_path = name
            existing.byte_size = len(payload)
    db.commit()
    return created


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
        files_created = seed_demo_files(db, uploaded_by=admin.id)
        print(f"[demo-seed] EMP-104 ready (id={emp.id}, email={emp.email})")
        print(f"[demo-seed] ADMIN ready (id={admin.id}, email={admin.email})")
        print(f"[demo-seed] Demo files upserted (new rows={files_created})")
        print("[demo-seed] Passwords are not written to the database in plaintext.")
        print("[demo-seed] EMP-104 has PUBLIC/INTERNAL access only (no auto CONFIDENTIAL/RESTRICTED).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
