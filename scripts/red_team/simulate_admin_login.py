"""Admin Login & Compromise Simulation Script.

Demonstrates:
1. TEST 1: Legitimate Admin login from authorized office workstation (Allowed, full admin access).
2. TEST 2: Attacker logging in with stolen Admin password from rogue machine (External IP / Rogue device).
3. Verification: Validates admin-level token permissions on /api/v1/admin/probe.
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
ADMIN_EMAIL = "admin@demo.local"
ADMIN_PASSWORD = "AdminPass123!"


def log(msg: str) -> None:
    now = datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {msg}", flush=True)


def http_request(
    path: str,
    method: str = "GET",
    token: str | None = None,
    client_ip: str | None = None,
    device_id: str | None = None,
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


def run_admin_simulation() -> None:
    print("=" * 80)
    print("        SECUREAI SOC - ADMIN LOGIN & SECURITY VERIFICATION")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # TEST 1: Legitimate Admin Login from Authorized Office Machine
    # -------------------------------------------------------------------------
    log("\n[TEST 1] Legitimate Admin Login (Authorized Workstation)...")
    time.sleep(0.5)
    status, res = http_request(
        "/api/v1/auth/login",
        method="POST",
        client_ip="10.0.0.15",
        device_id="ADMIN-WORKSTATION-01",
        data={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
            "city": "Mumbai",
            "country": "India",
        },
    )

    if status != 200 or not isinstance(res, dict) or "access_token" not in res:
        log(f"[-] Admin login failed: HTTP {status} ({res})")
        return

    admin_token = res["access_token"]
    user_info = res.get("user", {})
    log(f"   [+] Login SUCCESS! User: {user_info.get('name')} (Emp: {user_info.get('employee_code')})")
    log(f"   [+] JWT Session Token Received: {admin_token[:25]}... (valid)")

    # Accessing Admin-Restricted Resource
    log("   [*] Probing Admin-Only Route: /api/v1/admin/probe ...")
    p_status, p_res = http_request("/api/v1/admin/probe", method="GET", token=admin_token)
    log(f"   [+] Response (HTTP {p_status}): {p_res}")

    # -------------------------------------------------------------------------
    # TEST 2: Attacker Logging in with Stolen Admin Password from Rogue Kali Machine
    # -------------------------------------------------------------------------
    print()
    log("[TEST 2] Attacker Compromise: Logging in with stolen Admin Password from Rogue Machine...")
    time.sleep(0.5)
    hacker_ip = "198.51.100.77"
    hacker_device = "KALI-ADMIN-BREACH"

    h_status, h_res = http_request(
        "/api/v1/auth/login",
        method="POST",
        client_ip=hacker_ip,
        device_id=hacker_device,
        data={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,  # Attacker has the stolen password!
            "city": "Moscow",
            "country": "Russia",
        },
    )

    if h_status == 200 and isinstance(h_res, dict) and "access_token" in h_res:
        hacker_token = h_res["access_token"]
        log(f"   [!] Password accepted for {ADMIN_EMAIL}.")
        log(f"   [*] Attacker attempts admin operations from {hacker_ip}...")
        f_status, f_res = http_request("/api/v1/admin/probe", method="GET", token=hacker_token)
        log(f"   [+] Target probe result: HTTP {f_status} ({f_res})")
    else:
        log(f"   [+] Security Defense Triggered: HTTP {h_status} ({h_res})")

    print("\n" + "=" * 80)
    log("Admin Login & Security Verification Complete!")
    print("=" * 80)


if __name__ == "__main__":
    run_admin_simulation()
