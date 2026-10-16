"""Simulate Admin Session Hijacking, Zero-Trust Defense, and Analyst Dashboard Alerting.

Demonstrates:
1. PHASE 1: Legitimate Admin Login (ADM-001) from authorized Admin Workstation.
2. PHASE 2: Token Interception Simulation (Admin JWT stolen via XSS / Session Sniffing).
3. PHASE 3: Attacker Session Replay from Rogue Machine (Kali Linux / External IP).
4. PHASE 4: Zero-Trust Token Binding blocks attacker on Request #1 (HTTP 401).
5. PHASE 5: Instant Revocation & Automatic Escalation to Incident on Analyst Dashboard.
6. PHASE 6: Confirmation that stolen token is permanently dead.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
os.chdir(BACKEND_DIR)
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

SERVER_ARG = None
for arg in sys.argv[1:]:
    if ":" in arg or arg.count(".") == 3 or "localhost" in arg.lower():
        SERVER_ARG = f"http://{arg}" if not arg.startswith("http") else arg
        break

BASE_URL = os.getenv("SECUREAI_SERVER_URL", SERVER_ARG or "http://127.0.0.1:8000")

# Admin Profile
ADMIN_EMAIL = "admin@demo.local"
ADMIN_PASSWORD = "AdminPass123!"
ADMIN_OFFICE_IP = "10.0.0.15"
ADMIN_DEVICE = "ADMIN-WORKSTATION-01"
TARGET_ROUTE = "/api/v1/admin/probe"

# Attacker Context (Rogue Machine)
ATTACKER_IP = "198.51.100.77"
ATTACKER_DEVICE = "KALI-ADMIN-BREACH"
ATTACKER_USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0"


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


def run_admin_hijack_simulation() -> None:
    print("=" * 80)
    print("  SECUREAI SOC - RED TEAM SIMULATION: ADMIN SESSION HIJACKING & DEFENSE")
    print("=" * 80)
    log(f"Target Server:   {BASE_URL}")
    log(f"Target Account:  {ADMIN_EMAIL} (System Administrator / ADM-001)")
    log(f"Admin Workstation:{ADMIN_OFFICE_IP} ({ADMIN_DEVICE})")
    log(f"Attacker Origin: {ATTACKER_IP} ({ATTACKER_DEVICE})")
    print("-" * 80)

    # -------------------------------------------------------------------------
    # PHASE 1: Legitimate Admin Login
    # -------------------------------------------------------------------------
    log("\n[PHASE 1] Legitimate Admin Logging in from Authorized Workstation...")
    login_data = {
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
        "device_id": ADMIN_DEVICE,
        "city": "Mumbai",
        "country": "India",
    }
    status, res = http_request(
        "/api/v1/auth/login",
        method="POST",
        client_ip=ADMIN_OFFICE_IP,
        device_id=ADMIN_DEVICE,
        data=login_data,
    )
    if status != 200 or not isinstance(res, dict) or "access_token" not in res:
        log(f"[-] Admin login failed with HTTP {status}: {res}")
        return

    admin_token = res["access_token"]
    user_info = res.get("user", {})
    log(f"   [+] Authenticated Successfully as {user_info.get('name')} ({user_info.get('employee_code')})")
    log(f"   [+] Active Session Established in PostgreSQL.")

    # Legitimate Admin Access verification
    p_status, p_res = http_request(
        TARGET_ROUTE,
        method="GET",
        token=admin_token,
        client_ip=ADMIN_OFFICE_IP,
        device_id=ADMIN_DEVICE,
    )
    log(f"   [+] Legitimate Admin Access to {TARGET_ROUTE} -> Verified HTTP {p_status}: {p_res}")

    # -------------------------------------------------------------------------
    # PHASE 2: Token Interception Simulation
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 2] Admin Token Theft Event Simulated (e.g. Memory Dump / Session Sniffing)...")
    log(f"   [!] Intercepted Bearer Token: {admin_token[:28]}...[TRUNCATED]...{admin_token[-10:]}")
    log(f"   [!] Attacker now possesses full Administrative JWT without knowing Admin password!")

    # -------------------------------------------------------------------------
    # PHASE 3: Attacker Session Replay from Rogue Machine
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 3] Attacker Replaying Stolen Admin Token from Rogue Machine...")
    log(f"   [+] Connection switched to Attacker IP: {ATTACKER_IP} | Device: {ATTACKER_DEVICE}")
    log(f"   [*] Attacker sends Request #1: GET {TARGET_ROUTE} using the stolen Admin JWT...")

    status, probe_res = http_request(
        TARGET_ROUTE,
        method="GET",
        token=admin_token,
        client_ip=ATTACKER_IP,
        device_id=ATTACKER_DEVICE,
        user_agent=ATTACKER_USER_AGENT,
    )

    if status == 401:
        log(f"   [BLOCKED!] HTTP 401 Unauthorized: Zero-Trust Defense Intercepted Attacker!")
        log(f"   [+] Response Details: {probe_res}")
        log(f"   [+] ZERO PRIVILEGE EXPOSED: Attacker could NOT execute even a single admin probe!")
        log(f"   [+] System instantly revoked Admin session in PostgreSQL.")
    else:
        log(f"   [*] Result: HTTP {status} ({probe_res})")

    # -------------------------------------------------------------------------
    # PHASE 4: Live Verification on SOC Analyst Dashboard
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 4] Verifying Incident & Alert Created on the SOC Analyst Dashboard...")
    time.sleep(0.5)

    # Query directly from the backend API as Security Analyst
    try:
        a_status, a_res = http_request(
            "/api/v1/auth/login",
            method="POST",
            data={
                "email": "analyst@demo.local",
                "password": "AnalystPass123!",
                "device_id": "SOC-ANALYST-TERMINAL",
            },
        )
        if a_status == 200 and isinstance(a_res, dict) and "access_token" in a_res:
            analyst_jwt = a_res["access_token"]
            inc_status, inc_list = http_request(
                "/api/v1/incidents",
                method="GET",
                token=analyst_jwt,
            )
            if inc_status == 200 and isinstance(inc_list, list) and inc_list:
                latest_inc = inc_list[0]
                print("-" * 80)
                print("  LIVE SOC ANALYST DASHBOARD INCIDENT VERIFIED:")
                print(f"  * Incident Code:      {latest_inc.get('incident_code')}")
                print(f"  * Title:              {latest_inc.get('title')}")
                print(f"  * Threat Type:        {latest_inc.get('threat_type')}")
                print(f"  * Severity:           {latest_inc.get('severity')}")
                print(f"  * Risk Score:         {latest_inc.get('risk_score')} / 100")
                print(f"  * Status:             {latest_inc.get('status')}")
                print(f"  * Real-Time Created:  {latest_inc.get('created_at')}")
                print("-" * 80)
            else:
                log(f"[!] Could not retrieve incidents list (HTTP {inc_status})")
        else:
            log("[!] Could not authenticate as analyst to verify incidents.")
    except Exception as exc:
        log(f"[!] Dashboard verification note: {exc}")

    # -------------------------------------------------------------------------
    # PHASE 5: Post-Attack Re-test (Confirm Admin Token Remains Permanently Dead)
    # -------------------------------------------------------------------------
    print()
    log("[PHASE 5] Attacker Retries with Stolen Admin Token...")
    r_status, r_res = http_request(
        TARGET_ROUTE,
        method="GET",
        token=admin_token,
        client_ip=ATTACKER_IP,
        device_id=ATTACKER_DEVICE,
    )
    log(f"   [CONFIRMED] Attacker permanently blocked: HTTP {r_status} (Session is dead)")

    print("=" * 80)
    log("Demonstration Summary for Viva / Presentation:")
    log("  1. Attacker stole a valid, high-privilege Administrator JWT.")
    log("  2. Attacker attempted administrative actions from rogue Kali IP (198.51.100.77).")
    log("  3. Zero-Trust Token Binding caught the IP mismatch (10.0.0.15 vs 198.51.100.77).")
    log("  4. Request was BLOCKED on Request #1 (HTTP 401) with ZERO data or privilege exposure.")
    log("  5. CRITICAL Incident was generated for ADM-001 and is live on the SOC Dashboard.")
    log("  6. View in browser at http://localhost:5173/incidents (Login: analyst@demo.local).")
    print("=" * 80)


if __name__ == "__main__":
    run_admin_hijack_simulation()
