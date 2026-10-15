"""Seed Additional Employees for Multi-Employee Attack Demonstrations.

Creates:
- EMP-101: Priya Sharma (Finance) -> emp101@demo.local / Emp101Pass!
- EMP-102: Rohan Mehta (Engineering) -> emp102@demo.local / Emp102Pass!
- EMP-103: Ananya Iyer (Human Resources) -> emp103@demo.local / Emp103Pass!
"""

from __future__ import annotations

import os
import sys
from datetime import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
os.chdir(BACKEND_DIR)
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.security import hash_password
from app.database.models import BehaviourProfile, Role, User, UserDevice, UserRole
from app.database.session import SessionLocal

ADDITIONAL_EMPLOYEES = [
    {
        "code": "EMP-101",
        "name": "Priya Sharma",
        "email": "emp101@demo.local",
        "alt_email": "priya.sharma@demo.local",
        "password": "Emp101Pass!",
        "device_id": "FINANCE-LAPTOP-101",
        "city": "Mumbai",
        "country": "India",
    },
    {
        "code": "EMP-102",
        "name": "Rohan Mehta",
        "email": "emp102@demo.local",
        "alt_email": "rohan.mehta@demo.local",
        "password": "Emp102Pass!",
        "device_id": "DEV-MACBOOK-102",
        "city": "Bengaluru",
        "country": "India",
    },
    {
        "code": "EMP-103",
        "name": "Ananya Iyer",
        "email": "emp103@demo.local",
        "alt_email": "ananya.iyer@demo.local",
        "password": "Emp103Pass!",
        "device_id": "HR-THINKPAD-103",
        "city": "Delhi",
        "country": "India",
    },
]


def seed_employees() -> None:
    db = SessionLocal()
    try:
        role = db.query(Role).filter(Role.code == "EMPLOYEE").one()

        print("=" * 70)
        print("     SEEDING ADDITIONAL DEMO EMPLOYEES INTO POSTGRESQL")
        print("=" * 70)

        for emp_data in ADDITIONAL_EMPLOYEES:
            # Check if user already exists
            user = db.query(User).filter(User.employee_code == emp_data["code"]).first()
            if user is None:
                user = User(
                    employee_code=emp_data["code"],
                    name=emp_data["name"],
                    email=emp_data["email"],
                    password_hash=hash_password(emp_data["password"]),
                    is_active=True,
                    is_locked=False,
                )
                db.add(user)
                db.flush()
                db.add(UserRole(user_id=user.id, role_id=role.id))
                print(f"[+] Created User: {emp_data['name']} ({emp_data['code']}) -> {emp_data['email']}")
            else:
                user.name = emp_data["name"]
                user.password_hash = hash_password(emp_data["password"])
                user.is_active = True
                user.is_locked = False
                print(f"[*] Updated User: {emp_data['name']} ({emp_data['code']})")

            # Setup Behaviour Profile
            profile = db.query(BehaviourProfile).filter(BehaviourProfile.user_id == user.id).first()
            if profile is None:
                profile = BehaviourProfile(user_id=user.id)
                db.add(profile)
            profile.usual_login_start = time(9, 0)
            profile.usual_login_end = time(18, 0)
            profile.usual_city = emp_data["city"]
            profile.usual_country = emp_data["country"]
            profile.usual_locations = [emp_data["city"]]
            profile.average_daily_downloads = 6.0
            profile.average_downloads_per_hour = 1.0

            # Setup Known Corporate Device
            device = (
                db.query(UserDevice)
                .filter(UserDevice.user_id == user.id, UserDevice.device_id == emp_data["device_id"])
                .first()
            )
            if device is None:
                device = UserDevice(
                    user_id=user.id,
                    device_id=emp_data["device_id"],
                    label=emp_data["device_id"],
                    is_known=True,
                )
                db.add(device)
            else:
                device.is_known = True

            db.commit()

        print("-" * 70)
        print("All employee accounts successfully seeded and verified!")
        print("=" * 70)
    finally:
        db.close()


if __name__ == "__main__":
    seed_employees()
