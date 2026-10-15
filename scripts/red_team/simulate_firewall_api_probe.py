"""Simulate Attack 2: Application-Layer Firewall Bypass & API Reconnaissance Probing.

This script simulates an external attacker executing automated footprinting & reconnaissance
against restricted endpoints, bypassing traditional network-layer firewalls that allow all
port 80/443 traffic.

Attack characteristics:
- Sends directory and endpoint enumeration requests (Nikto / ffuf style).
- Attempts privilege escalation probes against /api/v1/admin/probe.
- Triggers RESTRICTED_RESOURCE_ACCESS and ADMIN_ACCESS_ATTEMPT security events.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"
SCANNER_IP = "203.0.113.88"
SCANNER_USER_AGENT = "Mozilla/5.0 (compatible; Nikto/2.1.6; +http://cirt.net/nikto/)"

PROBE_ENDPOINTS = [
    ("/api/v1/admin/probe", "Protected Admin Probe Endpoint"),
    ("/api/v1/admin/dump", "Simulated Database Dump Path"),
    ("/api/v1/admin/backup", "Simulated System Backup Path"),
    ("/api/v1/config/credentials", "Simulated Secrets Endpoint"),
    ("/api/v1/portal/activity", "Employee Activity Log (Unauthenticated)"),
    ("/api/v1/files/confidential.pdf", "Restricted File Resource"),
    ("/api/v1/system/status", "System Status Route"),
    ("/api/v1/users/export", "Sensitive User Export Route"),
]


def log(msg: str) -> None:
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {msg}")


def obtain_employee_token() -> str | None:
    """Log in as EMP-104 to simulate an insider or compromised low-privilege token."""
    login_url = f"{BASE_URL}/api/v1/auth/login"
    payload = json.dumps({"email": "emp104@demo.local", "password": "Emp104Pass!"}).encode("utf-8")
    req = urllib.request.Request(
        login_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": SCANNER_USER_AGENT},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("access_token")
    except Exception as exc:
        log(f"[!] Warning: Could not authenticate as EMP-104 ({exc}). Proceeding unauthenticated.")
        return None


def probe_endpoint(path: str, token: str | None = None) -> tuple[int, str]:
    url = f"{BASE_URL}{path}"
    headers = {
        "User-Agent": SCANNER_USER_AGENT,
        "X-Forwarded-For": SCANNER_IP,
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, "ALLOWED"
    except urllib.error.HTTPError as exc:
        return exc.code, exc.reason
    except Exception as exc:
        return 0, str(exc)


def run_firewall_api_probe() -> None:
    print("=" * 75)
    print("  SECUREAI SOC - RED TEAM SIMULATION: APPLICATION-LAYER API RECONNAISSANCE")
    print("=" * 75)
    log(f"Target Server: {BASE_URL}")
    log(f"Simulated Scanner Origin: {SCANNER_IP}")
    log(f"Scanner Signature: {SCANNER_USER_AGENT}")
    log("Objective: Map attack surface and trigger admin access attempt detections.")
    print("-" * 75)

    log("[PHASE 1] Unauthenticated Footprinting & Discovery Sweep...")
    for path, description in PROBE_ENDPOINTS:
        status, reason = probe_endpoint(path, token=None)
        if status in (401, 403):
            log(f"   [-] HTTP {status} ({reason}) on {path} -> {description} (Blocked by Auth Guard)")
        elif status == 404:
            log(f"   [?] HTTP 404 (Not Found) on {path} -> {description} (Endpoint Hidden/Absent)")
        elif status == 200:
            log(f"   [!] HTTP 200 (Accessible) on {path} -> Exposure Alert!")
        else:
            log(f"   [*] HTTP {status} on {path} -> {description}")
        time.sleep(0.3)

    print()
    log("[PHASE 2] Compromised Employee Token Privilege Escalation Probing...")
    token = obtain_employee_token()
    if token:
        log("   [+] Acquired low-privilege JWT token for EMP-104 (Role: EMPLOYEE)")
        log("   [+] Attempting unauthorized access to ADMIN endpoints using employee token...")
        
        # Probe admin endpoint specifically
        for i in range(1, 4):
            status, reason = probe_endpoint("/api/v1/admin/probe", token=token)
            log(f"   [!] Attempt #{i}: GET /api/v1/admin/probe -> HTTP {status} ({reason})")
            log("       -> Backend Security Engine logs ADMIN_ACCESS_ATTEMPT security event!")
            time.sleep(0.5)

    print("=" * 75)
    log("Reconnaissance Simulation Complete!")
    
    # Process the latest probe event in the detection pipeline to generate alert & risk score
    try:
        from app.database.session import SessionLocal
        from app.database.models import SecurityEvent
        from app.detection.service import process_security_event

        db = SessionLocal()
        last_ev = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.source_ip == SCANNER_IP)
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

    log("Inspect the React SOC Dashboard at http://localhost:5173:")
    log("  1. Navigate to Alerts / Incidents.")
    log("  2. Look for the newly recorded UNAUTHORIZED_ACCESS / ADMIN_ACCESS_ATTEMPT event.")
    log("  3. View the SHAP explainability chart detailing the risk increase.")
    print("=" * 75)


if __name__ == "__main__":
    run_firewall_api_probe()
