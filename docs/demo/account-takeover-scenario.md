# Official Account Takeover Demonstration Scenario

**Status:** Documented for research alignment. **Not implemented** as live attack logic in Phase 2.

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

Database support (Phase 2):

- `users.employee_code = EMP-104`
- `user_devices.device_id` / `label` for `OFFICE-LAPTOP-104`, `is_known = true`
- `behaviour_profiles.usual_login_start/end`, `usual_city = Pune`, `average_daily_downloads = 8`
- `company_files.classification = CONFIDENTIAL` for demo confidential files

---

## Attack sequence (future)

```text
18 failed logins
→ successful login at 03:00
→ unknown device
→ new location
→ admin access attempt
→ 650 confidential downloads
```

`security_events.occurred_at` must be able to store `03:00` even if the presentation runs in daytime.

When `DEMO_MODE=true` later, controlled internal demo tooling may create simulated historical `occurred_at` values. Clients must not arbitrarily spoof timestamps in normal mode.

---

## Expected future pipeline

```text
Event
→ Rules
→ Random Forest
→ Isolation Forest
→ Behaviour
→ Risk
→ Alert
→ Incident
```

Risk bands (reserved, not calculated in Phase 2):

```text
0–25 SAFE
26–50 LOW
51–75 MEDIUM
76–90 HIGH
91–100 CRITICAL
```

Do not hard-code a CRITICAL UI banner without real pipeline scores.
