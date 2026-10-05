# Official Account Takeover Demonstration Scenario

**Status:** Phases 5–8 pipeline implemented and test-validated through PRE-ML risk, alert, and incident. ML models are not implemented yet.

---

## Baseline — EMP-104

```text
Employee code: EMP-104
Role: EMPLOYEE
Usual location / city: Pune
Usual working hours: 09:00–18:00
Trusted device: OFFICE-LAPTOP-104
Average downloads: 8 per day
```

---

## Attack sequence

```text
EMP-104
↓
18 failed logins
↓
03:00 successful login
↓
unknown device
↓
new location
↓
admin access attempt
↓
650 confidential downloads
↓
BRUTE_FORCE
↓
SUSPICIOUS_LOGIN
↓
UNAUTHORIZED_ACCESS
↓
MASS_DOWNLOAD
↓
POSSIBLE_DATA_EXFILTRATION
↓
POSSIBLE_ACCOUNT_TAKEOVER
↓
PRE-ML Risk = 100
↓
CRITICAL
↓
Alert Created
↓
Incident Created
↓
Analyst Investigation
```

Validated Phase 8 outcomes:

- exactly **1 alert** and **1 incident**
- repeated processing reuses the same alert and incident
- primary threat `POSSIBLE_ACCOUNT_TAKEOVER`
- supporting threats retained
- `ml_score` / `anomaly_score` = NULL (not implemented)
- Random Forest / Isolation Forest / SHAP / full research risk: **NOT IMPLEMENTED**
- WebSockets: **DEFERRED**
- Full SOC dashboard: **NOT IMPLEMENTED**

`security_events.occurred_at` must be able to store `03:00` even if the presentation runs in daytime.
Clients must not arbitrarily spoof timestamps in normal mode.
