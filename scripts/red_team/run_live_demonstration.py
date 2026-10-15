"""Master Live Demonstration Runner for SecureAI SOC.

Interactive Red-Team Console for live evaluators and academic presentations.
Supports running:
1. Attack 1: Distributed Credential Spraying
2. Attack 2: Application-Layer Firewall Bypass & API Reconnaissance
3. Attack 3: EMP-104 Full Account Takeover Sequence
4. Complete End-to-End Demonstration Suite
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPTS_DIR.parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
PYTHON_EXE = BACKEND_DIR / ".venv" / "Scripts" / "python.exe"
if not PYTHON_EXE.exists():
    PYTHON_EXE = Path(sys.executable)


def banner() -> None:
    print(r"""
===========================================================================
  SECUREAI SOC - Intelligent Threat Detection & Incident Management
                Live Red-Team Demonstration Console
===========================================================================
    """)


def check_status() -> None:
    print("\n[+] Checking Local Environment Connectivity...")
    import urllib.request
    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/api/v1/health", timeout=3) as r:
            print(f"  -> FastAPI Backend: [ONLINE] (HTTP {r.status}) at http://127.0.0.1:8000")
    except Exception as exc:
        print(f"  -> FastAPI Backend: [OFFLINE] ({exc})")

    try:
        with urllib.request.urlopen("http://127.0.0.1:5173", timeout=3) as r:
            print(f"  -> React SOC UI:    [ONLINE] (HTTP {r.status}) at http://localhost:5173")
    except Exception:
        # Vite might be on IPv6 localhost
        try:
            with urllib.request.urlopen("http://localhost:5173", timeout=3) as r:
                print(f"  -> React SOC UI:    [ONLINE] (HTTP {r.status}) at http://localhost:5173")
        except Exception as exc:
            print(f"  -> React SOC UI:    [OFFLINE / NOT REACHED] ({exc})")


def run_attack_1() -> None:
    print("\n[*] Launching Attack 1: Distributed Credential Spraying...")
    target = SCRIPTS_DIR / "simulate_credential_spray.py"
    subprocess.run([str(PYTHON_EXE), str(target)])


def run_attack_2() -> None:
    print("\n[*] Launching Attack 2: Application-Layer Firewall Bypass & API Reconnaissance...")
    target = SCRIPTS_DIR / "simulate_firewall_api_probe.py"
    subprocess.run([str(PYTHON_EXE), str(target)])


def run_attack_3() -> None:
    print("\n[*] Launching Attack 3: EMP-104 Full Account Takeover Scenario...")
    code = """
from app.database.session import SessionLocal
from app.database.models import User
from app.demo.scenarios import seed_account_takeover_events
from app.detection.service import process_security_event

db = SessionLocal()
emp = db.query(User).filter(User.employee_code == 'EMP-104').first()
if not emp:
    print('EMP-104 user not found!')
else:
    anchor = seed_account_takeover_events(db, emp.id)
    print(f'Events seeded. Anchor event id: {anchor.id}')
    res = process_security_event(db, anchor.id)
    print(f'Pipeline processed. Final risk score: {res.risk.final_risk}')
    print(f'Alert: {res.alert.id if res.alert else None}, Incident: {res.incident.id if res.incident else None}')
db.close()
"""
    subprocess.run([str(PYTHON_EXE), "-c", code], cwd=str(BACKEND_DIR))


def run_attack_4() -> None:
    print("\n[*] Launching Attack 4: Live Session Hijacking & Active Defense...")
    target = SCRIPTS_DIR / "simulate_session_hijack.py"
    subprocess.run([str(PYTHON_EXE), str(target)])


def run_attack_5() -> None:
    print("\n[*] Launching Attack 5: Real Credentials Test (Genuine User vs. Hacker with Real Password)...")
    target = SCRIPTS_DIR / "simulate_credential_compromise.py"
    subprocess.run([str(PYTHON_EXE), str(target)])


def run_attack_6() -> None:
    print("\n[*] Launching Attack 6: Firewall Reconnaissance, WAF Block & Origin Shield Bypass Defense...")
    target = SCRIPTS_DIR / "simulate_firewall_bypass.py"
    subprocess.run([str(PYTHON_EXE), str(target)])


def menu() -> None:
    while True:
        banner()
        print("Select a Live Demonstration Scenario to Execute:")
        print("  [1] Attack 1: Distributed Credential Spraying (Anti-Brute Force Evasion)")
        print("  [2] Attack 2: Application-Layer Firewall Bypass & API Reconnaissance")
        print("  [3] Attack 3: Full Account Takeover Sequence (EMP-104 Scenario)")
        print("  [4] Attack 4: Live Session Hijacking & Zero-Trust Session Defense")
        print("  [5] Attack 5: Real Credentials Test (Genuine User vs. Hacker with Real Password)")
        print("  [6] Attack 6: Firewall Reconnaissance, WAF Block & Origin Shield Defense")
        print("  [7] Run All Scenarios in Sequence")
        print("  [8] Check System Health & URLs")
        print("  [0] Exit")
        print("-" * 75)
        choice = input("Enter choice [0-8]: ").strip()

        if choice == "1":
            run_attack_1()
        elif choice == "2":
            run_attack_2()
        elif choice == "3":
            run_attack_3()
        elif choice == "4":
            run_attack_4()
        elif choice == "5":
            run_attack_5()
        elif choice == "6":
            run_attack_6()
        elif choice == "7":
            run_attack_1()
            run_attack_2()
            run_attack_3()
            run_attack_4()
            run_attack_5()
            run_attack_6()
        elif choice == "8":
            check_status()
        elif choice == "0":
            print("\nExiting demonstration console. Goodbye!")
            break
        else:
            print("Invalid choice, please select 0-8.")
        input("\nPress [ENTER] to return to menu...")


def main() -> None:
    parser = argparse.ArgumentParser(description="SecureAI SOC Live Demonstration Runner")
    parser.add_argument(
        "--attack",
        choices=["1", "2", "3", "4", "5", "6", "all", "check"],
        help="Run attack directly without menu",
    )
    args = parser.parse_args()

    if args.attack == "1":
        banner()
        run_attack_1()
    elif args.attack == "2":
        banner()
        run_attack_2()
    elif args.attack == "3":
        banner()
        run_attack_3()
    elif args.attack == "4":
        banner()
        run_attack_4()
    elif args.attack == "5":
        banner()
        run_attack_5()
    elif args.attack == "6":
        banner()
        run_attack_6()
    elif args.attack == "all":
        banner()
        run_attack_1()
        run_attack_2()
        run_attack_3()
        run_attack_4()
        run_attack_5()
        run_attack_6()
    elif args.attack == "check":
        banner()
        check_status()
    else:
        menu()


if __name__ == "__main__":
    main()
