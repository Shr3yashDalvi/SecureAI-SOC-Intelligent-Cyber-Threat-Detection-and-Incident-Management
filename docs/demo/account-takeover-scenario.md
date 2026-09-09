# Official Account Takeover Demonstration Scenario

**Status:** Phases 5–7 pipeline implemented and test-validated (features → rules → behaviour → PRE-ML risk). Alerts/incidents and ML models still pending.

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

## Implemented raw sources

### Phase 3 (authentication)

- [x] `LOGIN_FAILED` / `LOGIN_SUCCESS`
- [x] `UNKNOWN_DEVICE_LOGIN` / `OFF_HOURS_LOGIN` / `NEW_LOCATION_LOGIN`
- [x] RBAC + `ADMIN_ACCESS_ATTEMPT` on admin probe denial

### Phase 4 (portal / files)

- [x] Employee portal
- [x] File browsing
- [x] File download
- [x] Restricted access attempt → `RESTRICTED_RESOURCE_ACCESS`
- [x] Admin access attempt → `ADMIN_ACCESS_ATTEMPT`
- [x] `FILE_VIEW` / `FILE_DOWNLOAD` / `SENSITIVE_FILE_ACCESS`

### Phases 5–7 (detection pipeline)

- [x] Feature correlation (`failed_logins_5_min`, downloads windows, device/location, …)
- [x] Deterministic rules: `BRUTE_FORCE`, `SUSPICIOUS_LOGIN`, `UNAUTHORIZED_ACCESS`,
      `MASS_DOWNLOAD`, `POSSIBLE_DATA_EXFILTRATION`, `POSSIBLE_ACCOUNT_TAKEOVER`
- [x] Behaviour score + PRE-ML risk floors (CRITICAL for full ATO sequence)
- [ ] Random Forest / Isolation Forest / SHAP
- [ ] Alerts / incidents

---

## Attack sequence (demo / integration test)

```text
18 failed logins
→ successful login at 03:00
→ unknown device
→ new location
→ admin access attempt
→ 650 confidential downloads
→ features + rules + behaviour + PRE_ML risk (CRITICAL)
→ alert → incident   [Phase 8+]
```

Expected PRE-ML outcomes for the controlled sequence:

- all six threats triggered
- final pre-ML risk ≥ 91 → `CRITICAL`
- `ml_score` / `anomaly_score` = NULL
- no Alert / Incident rows yet

`security_events.occurred_at` must be able to store `03:00` even if the presentation runs in daytime.
Clients must not arbitrarily spoof timestamps in normal mode.
