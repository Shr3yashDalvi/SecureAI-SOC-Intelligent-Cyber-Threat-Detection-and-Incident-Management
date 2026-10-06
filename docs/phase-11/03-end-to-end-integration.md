# End-to-End Integration

Validated against live PostgreSQL (native cluster, database `secureai_soc`).

## Path

Employee / Analyst / Admin / Auditor → React → FastAPI → PostgreSQL →
events → correlation → features → rules + RF + IF + behaviour → SHAP →
FULL hybrid risk → floors → alert → incident → SOC UI.

## EMP-104 Account Takeover (live)

Sequence used the existing demo helper (`app/demo/scenarios.py`), not a second demo:

- 18 failed logins
- successful login at 03:00 IST
- unknown device
- new location (Mumbai)
- admin access attempt
- 650 confidential downloads

Live persisted result:

```text
Employee: EMP-104
ML / Anomaly / Rules / Behaviour: 100 / 100 / 100 / 100
Weighted base risk: 100
Floor applied: no (weighted already CRITICAL)
Final: 100 CRITICAL
Mode: FULL
Alerts: 1 (ALT-0001)
Incidents: 1 (INC-0001)
Threats: BRUTE_FORCE, SUSPICIOUS_LOGIN, UNAUTHORIZED_ACCESS,
         MASS_DOWNLOAD, POSSIBLE_DATA_EXFILTRATION, POSSIBLE_ACCOUNT_TAKEOVER
```

Reprocessing the same event reused the same alert and incident.

## Low-and-slow

The live PostgreSQL benchmark uses the existing 144-download / 8-hour sequence on an
isolated employee profile so EMP-104 account-takeover rows do not contaminate
feature windows. Weights, floors, models, and thresholds were not retuned.

```text
Downloads: 144
Max / 10 min: 4
MASS_DOWNLOAD: NOT TRIGGERED
ML: 2.0
Anomaly: 78.4795
Behaviour: 39.48
Final: 26.2419 LOW
```

## Automated tests

Default `pytest` uses in-memory SQLite except tests marked `postgres`, which skip when the database is unreachable and run when `backend/.env` points at a live instance.
