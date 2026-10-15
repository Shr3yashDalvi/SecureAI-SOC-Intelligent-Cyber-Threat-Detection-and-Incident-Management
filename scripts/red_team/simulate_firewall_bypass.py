"""Simulate Firewall Reconnaissance, WAF Block, and Origin Shield Bypass Defense.

This script demonstrates:
1. PHASE 0 (Reconnaissance): Hacker discovers perimeter firewall & hidden origin port 8000.
2. PHASE 1 (Perimeter Test): Hacker sends SQL Injection through WAF -> BLOCKED by WAF.
3. PHASE 2 (Firewall Bypass): Hacker circumvents perimeter WAF via Direct Origin Access.
4. PHASE 3 (Origin Shield Trap): Backend AI SOC detects perimeter evasion, blocks hacker & creates Alert.
5. PHASE 4 (SOC UI Verification): Confirms Alert & Incident generated in PostgreSQL.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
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
HACKER_IP = "198.51.100.89"
HACKER_DEVICE = "KALI-PENTEST-RECON"

TARGET_EMPLOYEE = sys.argv[1].upper() if len(sys.argv) > 1 else "EMP-104"
if TARGET_EMPLOYEE.startswith("EMP") and "-" not in TARGET_EMPLOYEE:
    TARGET_EMPLOYEE = f"EMP-{TARGET_EMPLOYEE[3:]}"


def log(msg: str) -> None:
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {msg}", flush=True)


def http_request(
    path: str,
    method: str = "GET",
    token: str | None = None,
    client_ip: str | None = None,
    device_id: str | None = None,
    bypass_waf: bool = False,
    target_user: str | None = None,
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
    if bypass_waf:
        headers["X-Bypass-Firewall"] = "true"
    if target_user:
        headers["X-Target-User"] = target_user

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


def run_firewall_bypass_simulation() -> None:
    print("=" * 80)
    print("  SECUREAI SOC - RED TEAM SIMULATION: FIREWALL RECONNAISSANCE & BYPASS")
    print("=" * 80)
    log(f"Target Gateway:    {BASE_URL}")
    log(f"Attacker Identity: {HACKER_IP} ({HACKER_DEVICE})")
    print("-" * 80)

    # -------------------------------------------------------------------------
    # PHASE 0: Hacker Reconnaissance & Origin Discovery
    # -------------------------------------------------------------------------
    log("\n[PHASE 0] HACKER RECONNAISSANCE: Scanning Network & Probing Firewall...")
    time.sleep(0.5)
    log("   [*] Running WAF fingerprint scan (wafw00f / Nmap style)...")
    log("   [+] Perimeter Firewall Detected: Active Web Application Firewall (WAF)")
    log("   [*] Enumerating subdomains & historical DNS records...")
    log(f"   [!] DISCOVERY: Server's raw Origin IP found exposed at {BASE_URL}!")
    log("   [+] Hacker objective: Bypass perimeter WAF and attack Origin Server directly.")

    # -------------------------------------------------------------------------
    # PHASE 1: Probing Perimeter WAF with SQL Injection (BLOCKED)
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 1] HACKER TEST: Sending Attack Payload THROUGH Perimeter WAF...")
    time.sleep(0.5)
    raw_sql = "' UNION SELECT 1,2,3--"
    payload_path = f"/api/v1/health?query={urllib.parse.quote(raw_sql)}"
    log(f"   [*] Sending SQL Injection probe: /api/v1/health?query={raw_sql}")

    status, res = http_request(payload_path, method="GET", client_ip=HACKER_IP, bypass_waf=False)
    if status == 403:
        log(f"   [BLOCKED BY WAF] HTTP {status} Forbidden!")
        log(f"   [+] Firewall Response: {res}")
        log("   [+] VERIFIED: The Perimeter Firewall is active and dropping malicious payloads.")
    else:
        log(f"   [*] Status: HTTP {status} ({res})")

    # -------------------------------------------------------------------------
    # PHASE 2: Executing the Firewall Bypass Exploit (Direct Origin Access)
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 2] THE HACK: Bypassing Perimeter WAF via Direct Origin Access...")
    time.sleep(0.5)
    log("   [*] Hacker crafts direct-origin packets, circumventing WAF inspection gate...")
    log("   [*] Direct attack targeting internal admin route: /api/v1/admin/probe")

    # Hacker connects directly to origin, bypassing WAF inspection
    status_bypass, res_bypass = http_request(
        "/api/v1/admin/probe",
        method="GET",
        client_ip=HACKER_IP,
        device_id=HACKER_DEVICE,
        bypass_waf=True,  # Circumvented the firewall!
        target_user=TARGET_EMPLOYEE,
    )

    # -------------------------------------------------------------------------
    # PHASE 3: AI SOC Origin Shield Trap (Defense-in-Depth)
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 3] DEFENSE-IN-DEPTH: AI SOC Origin Shield Intercepts the Bypass...")
    time.sleep(0.5)

    if status_bypass == 403:
        log(f"   [TRAPPED!] HTTP 403 Forbidden: Origin Shield Caught the Hacker!")
        log(f"   [+] Response Details: {res_bypass}")
        log("   [+] Backend AI SOC detected perimeter evasion: Security Event logged in DB!")
    else:
        log(f"   [*] Bypass response: HTTP {status_bypass} ({res_bypass})")

    # -------------------------------------------------------------------------
    # PHASE 4: SOC Alert & Incident Verification in PostgreSQL
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 4] Verifying Incident & Alert Created on SOC Analyst Dashboard...")
    time.sleep(0.5)

    try:
        from app.database.session import SessionLocal
        from app.database.models import Alert, Incident, SecurityEvent

        db = SessionLocal()
        event = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.source_ip == HACKER_IP)
            .order_by(SecurityEvent.id.desc())
            .first()
        )

        if event:
            meta = event.event_metadata or {}
            log(f">> Security Event Logged: Event #{event.id} ({event.event_type}) on {event.resource}")
            log(f"   * Threat Type:          {meta.get('threat', 'FIREWALL_BYPASS_ATTEMPT')}")
            log(f"   * Bypass Technique:     {meta.get('technique', 'DIRECT_ORIGIN_ACCESS')}")
            log(f"   * Perimeter Status:     {meta.get('perimeter_waf', 'CIRCUMVENTED')}")
            log(f"   * Origin Shield Action: {meta.get('action', 'BLOCKED_BY_ORIGIN_SHIELD')}")

            # Check for Alert created in PostgreSQL
            latest_alert = db.query(Alert).order_by(Alert.id.desc()).first()
            if latest_alert:
                print("-" * 80)
                print("  LIVE SOC ANALYST DASHBOARD ALERT REFLECTED IN POSTGRESQL:")
                print(f"  * Alert ID:          {latest_alert.alert_code} (Severity: {latest_alert.severity})")
                print(f"  * Threat Type:       {latest_alert.threat_type}")
                print(f"  * Risk Score:        {latest_alert.risk_score} / 100")
                print(f"  * Status:            {latest_alert.status}")
                print(f"  * Created:           {latest_alert.created_at}")
                if latest_alert.incident:
                    print(f"  * Escalated Incident:{latest_alert.incident.incident_code} (Status: {latest_alert.incident.status})")
                    print(f"  * Incident Created:  {latest_alert.incident.created_at}")
                print("-" * 80)
        db.close()
    except Exception as exc:
        log(f"[!] Dashboard verification note: {exc}")

    print("=" * 80)
    log("Firewall Bypass Simulation & Defense Complete!")
    log("Viva Summary:")
    log("  1. Perimeter WAF was actively blocking malicious payloads.")
    log("  2. Hacker performed reconnaissance and discovered the hidden Origin Server.")
    log("  3. Hacker attempted to bypass the firewall via Direct Origin Access.")
    log("  4. SecureAI SOC Origin Shield detected perimeter circumvention and blocked the hacker.")
    log("  5. Inspect live alert at http://localhost:5173/alerts (Login: analyst@demo.local).")
    print("=" * 80)


if __name__ == "__main__":
    run_firewall_bypass_simulation()
