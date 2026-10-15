"""Simulate Attack 1: Distributed Credential Spraying (MITRE T1110.003).

This script simulates an external attacker attempting horizontal credential spraying
against multiple corporate accounts on the running SecureAI SOC API.

Attack characteristics:
- Tests common passwords across multiple accounts (emp104, admin, analyst, auditor).
- Evades single-user account lockout thresholds by limiting attempts per user.
- Emits real-time HTTP requests to POST /api/v1/auth/login.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from datetime import datetime

TARGET_URL = "http://127.0.0.1:8000/api/v1/auth/login"
SIMULATED_ATTACKER_IP = "198.51.100.44"
USER_AGENT = "Attacker-Hydra/9.5 (Kali-Linux; x86_64)"

TARGET_ACCOUNTS = [
    ("emp104@demo.local", "Employee 104"),
    ("admin@demo.local", "Demo Administrator"),
    ("analyst@demo.local", "SOC Analyst"),
    ("auditor@demo.local", "System Auditor"),
]

PASSWORDS_TO_SPRAY = [
    "Winter2026!",
    "CompanyWelcome123!",
    "Password@2026",
    "AdminPass123!",  # Known valid for admin if seeded
]


def log(msg: str) -> None:
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {msg}")


def send_login_attempt(email: str, password: str) -> tuple[int, dict]:
    payload = json.dumps({"email": email, "password": password}).encode("utf-8")
    req = urllib.request.Request(
        TARGET_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
            "X-Forwarded-For": SIMULATED_ATTACKER_IP,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return resp.status, data
    except urllib.error.HTTPError as exc:
        try:
            err_data = json.loads(exc.read().decode("utf-8"))
        except Exception:
            err_data = {"error": exc.reason}
        return exc.code, err_data
    except Exception as exc:
        return 0, {"error": str(exc)}


def run_credential_spray() -> None:
    print("=" * 75)
    print("  SECUREAI SOC - RED TEAM SIMULATION: DISTRIBUTED CREDENTIAL SPRAYING")
    print("=" * 75)
    log(f"Target API Endpoint: {TARGET_URL}")
    log(f"Simulated Attacker Origin: {SIMULATED_ATTACKER_IP}")
    log(f"Target Accounts: {len(TARGET_ACCOUNTS)}")
    log("Strategy: Low-frequency horizontal password spray across target roster.")
    print("-" * 75)

    total_attempts = 0
    successful_breaches = 0

    for round_num, password in enumerate(PASSWORDS_TO_SPRAY, start=1):
        log(f">> SPRAY ROUND {round_num}/{len(PASSWORDS_TO_SPRAY)} using password candidate: '{password}'")
        for email, display_name in TARGET_ACCOUNTS:
            total_attempts += 1
            status, res = send_login_attempt(email, password)
            if status == 200:
                log(f"   [!] SUCCESS (200) -> {email} ({display_name}): VALID CREDENTIAL FOUND!")
                successful_breaches += 1
            elif status == 401:
                detail = res.get("detail", {}).get("message", "Invalid credentials")
                log(f"   [-] REJECTED (401) -> {email}: {detail}")
            elif status == 403:
                log(f"   [X] LOCKED/DISABLED (403) -> {email}: Account protection engaged!")
            else:
                log(f"   [?] STATUS ({status}) -> {email}: {res}")
            time.sleep(0.5)
        print()

    print("=" * 75)
    log(f"Spray Completed: {total_attempts} requests sent, {successful_breaches} matches found.")
    
    # Process the latest event in the detection pipeline to generate alert & risk score
    try:
        from app.database.session import SessionLocal
        from app.database.models import SecurityEvent
        from app.detection.service import process_security_event

        db = SessionLocal()
        last_ev = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.source_ip == SIMULATED_ATTACKER_IP)
            .order_by(SecurityEvent.id.desc())
            .first()
        )
        if last_ev:
            log(f">> Evaluating Attack in Detection Pipeline on Event #{last_ev.id} ({last_ev.event_type})...")
            res = process_security_event(db, last_ev.id)
            log(f"   [+] Final Risk Score: {res.risk.final_risk} ({res.risk.risk_level})")
            log(f"   [+] Triggered Threats: {[k for k, v in res.rules.triggered_threats.items() if v]}")
            if res.alert:
                log(f"   [!] Alert Created: Alert #{res.alert.id} (Severity: {res.alert.severity})")
            if res.incident:
                log(f"   [!] Incident Escalated: Incident #{res.incident.id} (Severity: {res.incident.severity})")
        db.close()
    except Exception as exc:
        log(f"[*] Note: Background processing completed ({exc})")

    log("Now check your React SOC Dashboard at http://localhost:5173:")
    log("  1. Check the Alerts view for authentication anomaly events.")
    log("  2. Observe how the detection engine correlates multiple failures from source IP 198.51.100.44.")
    print("=" * 75)


if __name__ == "__main__":
    run_credential_spray()
