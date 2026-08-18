# Official Demonstration Scenario

**Phase:** 0 — this is the **official Version 1 demo narrative** for the whole team.

Do **not** hard-code a CRITICAL result in software unless later detection data actually supports it.

---

## 1. Normal employee baseline

```text
Employee: EMP-104
Normal location: Pune
Normal login hours: 9 AM–6 PM
Known device: OFFICE-LAPTOP-104
Average file downloads: 8/day
```

This baseline feeds Version 1 user-behaviour analysis (simple statistical / rule-based profiles are allowed).

---

## 2. Simulated attack

```text
18 failed login attempts
→ successful login at 3 AM
→ unknown device
→ new location
→ admin-page access attempt
→ 650 confidential-file downloads
```

Interpretation against frozen catalogues:

| Step | Likely events | Threat contribution |
| --- | --- | --- |
| 18 failed logins | `LOGIN_FAILED` (×18) | Brute force (example rule: >10 failures / 5 minutes) |
| Success at 3 AM | `LOGIN_SUCCESS`, `OFF_HOURS_LOGIN` | Suspicious login; possible ATO sequence |
| Unknown device | `UNKNOWN_DEVICE_LOGIN` / `DEVICE_SEEN` | Suspicious login; possible ATO |
| New location | `NEW_LOCATION_LOGIN` | Suspicious login; possible ATO |
| Admin page attempt | `ADMIN_ACCESS_ATTEMPT` | Unauthorized access; possible ATO |
| 650 confidential downloads | `FILE_DOWNLOAD`, `SENSITIVE_FILE_ACCESS`, `MASS_FILE_DOWNLOAD` | Mass download; possible exfiltration; possible ATO |

---

## 3. Expected system behaviour

```text
security events created
→ brute-force rule triggered
→ ML classification produced
→ Isolation Forest anomaly evaluated
→ behaviour deviation evaluated
→ combined risk calculated
→ CRITICAL result
→ alert created
→ incident created
→ analyst investigates
→ response recommended
→ admin approves/simulates response
→ incident resolved
→ audit history preserved
```

“CRITICAL result” is the **intended demonstration outcome** if the pipeline scores as in `RISK_SCORING.md`. It is not a license to fake the score in code.

Worked example (illustrative arithmetic only):

```text
ML Score        = 92
Anomaly Score   = 88
Rule Score      = 100
Behaviour Score = 85
Final Risk      ≈ 92  → CRITICAL
```

Policy: CRITICAL → create **alert + incident**.

---

## 4. Analyst and admin path (demo)

1. `SECURITY_ANALYST` opens the incident (`NEW` → `ASSIGNED` → `UNDER_INVESTIGATION`).
2. Reviews related events, triggered rules, ML output, anomaly and behaviour breakdown.
3. Confirms threat (or marks false positive if data did not support it).
4. Recommends e.g. `LOCK_ACCOUNT`, `REVOKE_SESSIONS`, `FORCE_PASSWORD_RESET`, `RESTRICT_FILE_ACCESS`.
5. `ADMIN` approves or the team **simulates** the action; the system does not auto-lock solely from ML.
6. Incident moves `CONTAINED` → `RESOLVED` → `CLOSED`.
7. `AUDITOR` can read the history.

---

## 5. What the demo is not

- Not a real attack on a production company.
- Not proof of a specific ML accuracy.
- Not network packet capture (those events are future scope).
- Not automatic silent account destruction.
