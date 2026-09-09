# Official Account Takeover Demonstration Scenario

**Status:** Raw activity sources partially implemented (Phases 3–4). Full attack correlation / detection still pending.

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

---

## Still pending

- [ ] Brute-force correlation / SOC rules
- [ ] Mass-download detection (`MASS_FILE_DOWNLOAD`)
- [ ] Controlled 03:00 demo event injector
- [ ] Random Forest / Isolation Forest / SHAP
- [ ] Risk scoring
- [ ] Alerts / incidents

---

## Attack sequence (future end-to-end demo)

```text
18 failed logins
→ successful login at 03:00
→ unknown device
→ new location
→ admin access attempt
→ 650 confidential downloads
→ detection → risk → alert → incident
```

`security_events.occurred_at` must be able to store `03:00` even if the presentation runs in daytime.
Clients must not arbitrarily spoof timestamps in normal mode.
