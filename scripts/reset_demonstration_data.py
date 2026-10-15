"""Reset Demonstration Activity & Event History.

Clears:
- Security Events, Logins & Sessions
- Incidents & Notes/Actions
- Alerts
- ML Predictions, Anomaly Results, Risk Assessments, Rule Results
- Audit Logs
- Unlocks all user accounts

Preserves:
- All Users (EMP-101 to EMP-104, ADM-001, SOC-001, AUD-001)
- Roles & User Roles
- Known Corporate Devices
- Behavioural Baselines
- Files & Permissions
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
os.chdir(BACKEND_DIR)
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import text
from app.database.session import SessionLocal
from app.database.models import User


def reset_demo_data() -> None:
    db = SessionLocal()
    try:
        print("=" * 70)
        print("      SECUREAI SOC - RESETTING EVENT LOGS & SESSIONS")
        print("=" * 70)

        # Truncate transactional / activity tables in cascade order
        tables_to_clear = [
            "incident_actions",
            "incident_notes",
            "incidents",
            "alerts",
            "analyst_feedback",
            "rule_results",
            "risk_assessments",
            "ml_predictions",
            "anomaly_results",
            "event_feature_snapshots",
            "audit_logs",
            "user_sessions",
            "security_events",
        ]

        print("[*] Clearing event logs, sessions, alerts, and incident history...")
        for table in tables_to_clear:
            db.execute(text(f"TRUNCATE TABLE {table} RESTART IDENTITY CASCADE;"))
            print(f"    -> Cleared: {table}")

        # Unlock all user accounts and reset failure counters
        print("[*] Unlocking all employee & admin accounts...")
        db.query(User).update(
            {
                User.is_locked: False,
                User.failed_login_count: 0,
                User.locked_until: None,
            }
        )

        db.commit()
        print("-" * 70)
        print("[+] SUCCESS: Database history cleared!")
        print("    - All users, roles, files, and baseline profiles are PRESERVED.")
        print("    - All messy old logins, sessions, and alerts have been REMOVED.")
        print("    - Next simulated attack will start with clean incident INC-0001.")
        print("=" * 70)
    except Exception as exc:
        db.rollback()
        print(f"[-] Error resetting data: {exc}")
    finally:
        db.close()


if __name__ == "__main__":
    reset_demo_data()
