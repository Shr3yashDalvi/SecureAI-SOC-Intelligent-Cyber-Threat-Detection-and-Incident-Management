# Official Account Takeover Demonstration Scenario

**Status:** Phase 9 FULL ML pipeline implemented and test-validated through
prediction, anomaly detection, SHAP, risk, alert, and incident.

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
Random Forest + Isolation Forest + SHAP
↓
FULL Risk + existing risk floor
↓
CRITICAL
↓
Alert Created
↓
Incident Created
↓
Analyst Investigation
```

Validated Phase 9 outcomes:

- exactly **1 alert** and **1 incident**
- repeated processing reuses the same alert and incident
- primary threat `POSSIBLE_ACCOUNT_TAKEOVER`
- supporting threats retained
- Random Forest prediction, ML Attack Score, Isolation Forest raw/normalized
  anomaly result, and SHAP factors are persisted
- calculation mode is `FULL` when both artifacts are available
- the authoritative Phase 7 takeover risk floor remains active
- unavailable artifacts produce explicit `PRE_ML` fallback, not zero scores
- WebSockets: **DEFERRED**
- SOC dashboard: Phase 10 implemented (`GET /api/v1/dashboard/overview`, API snapshot with manual refresh)

`security_events.occurred_at` must be able to store `03:00` even if the presentation runs in daytime.
Clients must not arbitrarily spoof timestamps in normal mode.
