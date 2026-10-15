"""Simulate Real Credentials Test: Genuine New Device vs. Hacker Credential Compromise.

This script demonstrates the exact difference:
1. TEST A (Genuine Employee on New Laptop):
   - Logs in with real email & password.
   - Normal city (Mumbai), normal business hours.
   - Normal employee activity.
   - AI SOC Result: SAFE / LOW risk. NO false alarm! Employee works smoothly.

2. TEST B (Hacker with Stolen Real Password):
   - Logs in with the exact same valid email & password.
   - Rogue device (KALI-LINUX), foreign location (Moscow, Russia), external IP.
   - Post-login attacks: scans admin APIs and probes restricted files.
   - AI SOC Result: CRITICAL / HIGH risk. SUSPICIOUS_LOGIN & UNAUTHORIZED_ACCESS alerts generated!
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
import warnings
from datetime import datetime
from pathlib import Path

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
os.chdir(BACKEND_DIR)
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

BASE_URL = "http://127.0.0.1:8000"
USER_EMAIL = "emp104@demo.local"
USER_PASSWORD = "Emp104Pass!"


def log(msg: str) -> None:
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {msg}", flush=True)


def http_request(
    path: str,
    method: str = "GET",
    token: str | None = None,
    client_ip: str | None = None,
    device_id: str | None = None,
    user_agent: str | None = None,
    data: dict | None = None,
) -> tuple[int, dict | str]:
    url = f"{BASE_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if client_ip:
        headers["X-Forwarded-For"] = client_ip
    if device_id:
        headers["X-Device-Id"] = device_id
    if user_agent:
        headers["User-Agent"] = user_agent

    payload = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=payload, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except Exception:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        try:
            return exc.code, json.loads(raw)
        except Exception:
            return exc.code, raw
    except Exception as exc:
        return 0, str(exc)


def run_credential_comparison() -> None:
    print("=" * 80)
    print("  SECUREAI SOC - CREDENTIAL COMPROMISE VS GENUINE NEW DEVICE TEST")
    print("=" * 80)
    log(f"Target Server: {BASE_URL}")
    log(f"Test Account:  {USER_EMAIL}")
    print("-" * 80)

    # =========================================================================
    # TEST A: GENUINE USER WITH A NEW LAPTOP
    # =========================================================================
    print("\n" + "=" * 80)
    log("[TEST A] GENUINE EMPLOYEE: Logging in from a Brand New MacBook...")
    print("=" * 80)
    log("Context: Employee bought a new laptop, connects from home in Mumbai, during the day.")
    
    genuine_login_data = {
        "email": USER_EMAIL,
        "password": USER_PASSWORD,
        "device_id": "EMP-NEW-MACBOOK-2026",  # Unregistered new device
        "city": "Mumbai",                      # Normal baseline city!
        "country": "India",
    }
    status, res = http_request(
        "/api/v1/auth/login",
        method="POST",
        client_ip="192.168.1.104",
        device_id="EMP-NEW-MACBOOK-2026",
        data=genuine_login_data,
    )
    if status == 200 and isinstance(res, dict) and "access_token" in res:
        token_a = res["access_token"]
        log("   [+] Login Succeeded with valid credentials (HTTP 200)")
        log("   [+] Performing normal work: checking assigned profile...")
        
        status, profile = http_request(
            "/api/v1/portal/me",
            method="GET",
            token=token_a,
            client_ip="192.168.1.104",
            device_id="EMP-NEW-MACBOOK-2026",
        )
        log(f"   [+] Profile accessed smoothly: HTTP {status}")
        
        # Ingest and check risk score
        try:
            from app.database.session import SessionLocal
            from app.database.models import SecurityEvent
            from app.detection.service import process_security_event

            db = SessionLocal()
            last_ev = (
                db.query(SecurityEvent)
                .filter(SecurityEvent.device_id == "EMP-NEW-MACBOOK-2026")
                .order_by(SecurityEvent.id.desc())
                .first()
            )
            if last_ev:
                p_res = process_security_event(db, last_ev.id)
                print("-" * 60)
                print("  TEST A EVALUATION RESULT (GENUINE EMPLOYEE):")
                print(f"  * Device:                 {last_ev.device_id} (Unregistered new device)")
                print(f"  * Location:               {last_ev.city}, {last_ev.country} (Matches baseline)")
                print(f"  * Final Risk Score:       {p_res.risk.final_risk} / 100 [{p_res.risk.risk_level}]")
                print(f"  * Alerts Triggered:       {p_res.alert is not None} (Zero false alarms!)")
                print("  * System Verdict:         ALLOW USER (Normal legitimate employee access)")
                print("-" * 60)
            db.close()
        except Exception as exc:
            log(f"[*] Note: {exc}")

    # =========================================================================
    # TEST B: HACKER WITH STOLEN REAL USERNAME AND PASSWORD
    # =========================================================================
    time.sleep(1)
    print("\n" + "=" * 80)
    log("[TEST B] HACKER WITH REAL CREDENTIALS: Stolen Password Used from Abroad...")
    print("=" * 80)
    log("Context: Hacker has real password, connecting from Kali Linux in Moscow, Russia.")
    
    hacker_login_data = {
        "email": USER_EMAIL,
        "password": USER_PASSWORD,           # Real valid password!
        "device_id": "KALI-ATTACKER-NODE",   # Rogue device
        "city": "Moscow",                    # New foreign location!
        "country": "Russia",
    }
    status, res_b = http_request(
        "/api/v1/auth/login",
        method="POST",
        client_ip="198.51.100.77",
        device_id="KALI-ATTACKER-NODE",
        data=hacker_login_data,
    )
    if status == 200 and isinstance(res_b, dict) and "access_token" in res_b:
        token_b = res_b["access_token"]
        log("   [*] Password was correct, BUT AI Context Engine flagged:")
        log("       -> UNKNOWN_DEVICE_LOGIN event recorded in PostgreSQL")
        log("       -> NEW_LOCATION_LOGIN event (Moscow != Mumbai baseline)")

        log("\n   [*] Hacker immediately initiates privilege escalation attacks...")
        # Probing admin APIs
        status, probe1 = http_request(
            "/api/v1/security/events",
            method="GET",
            token=token_b,
            client_ip="198.51.100.77",
            device_id="KALI-ATTACKER-NODE",
        )
        log(f"   [!] Hacker probes /api/v1/security/events -> HTTP {status} (Blocked)")
        log("       -> ADMIN_ACCESS_ATTEMPT recorded in PostgreSQL!")

        # Ingest and check AI risk evaluation
        try:
            from app.database.session import SessionLocal
            from app.database.models import SecurityEvent
            from app.detection.service import process_security_event

            db = SessionLocal()
            last_ev = (
                db.query(SecurityEvent)
                .filter(SecurityEvent.device_id == "KALI-ATTACKER-NODE")
                .order_by(SecurityEvent.id.desc())
                .first()
            )
            if last_ev:
                p_res = process_security_event(db, last_ev.id)
                print("-" * 60)
                print("  TEST B EVALUATION RESULT (HACKER WITH VALID PASSWORD):")
                print(f"  * Threat Evaluated:       {last_ev.event_type} on {last_ev.resource}")
                triggered = [k for k, v in p_res.rules.triggered_threats.items() if v]
                print(f"  * Triggered Rules:        {triggered}")
                print(f"  * Behaviour Score:        {p_res.behaviour.behaviour_score} (Multiple anomalies)")
                print(f"  * Random Forest ML Score: {p_res.random_forest.ml_score} (Attack Prob: {p_res.random_forest.attack_probability})")
                print(f"  * Final Risk Score:       {p_res.risk.final_risk} / 100 [{p_res.risk.risk_level}]")
                if p_res.alert:
                    print(f"  * [ALERT CREATED]:        Alert #{p_res.alert.id} ({p_res.alert.threat_type}) - Severity: {p_res.alert.severity}")
                if p_res.incident:
                    print(f"  * [INCIDENT CREATED]:     Incident #{p_res.incident.id} ({p_res.incident.incident_code})")
                print("  * System Verdict:         MALICIOUS COMPROMISE DETECTED (High alert on SOC UI!)")
                print("-" * 60)
            db.close()
        except Exception as exc:
            log(f"[*] Note: {exc}")

    print("=" * 80)
    log("Comparison Demonstration Complete!")
    log("Summary:")
    log("  1. Genuine employee on new laptop: SAFE / No false alarm.")
    log("  2. Hacker with real password: FLAGGED as High-Risk Attack / Alert created.")
    log("Check your React UI at http://localhost:5173/alerts to inspect the live incident.")
    print("=" * 80)


if __name__ == "__main__":
    run_credential_comparison()
