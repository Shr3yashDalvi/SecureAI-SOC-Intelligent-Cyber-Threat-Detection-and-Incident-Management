# Detection Rules and Behaviour Baselines

Rules are deterministic. Thresholds are **configurable prototype values**, not industry standards.

Threat codes:

```text
BRUTE_FORCE
SUSPICIOUS_LOGIN
UNAUTHORIZED_ACCESS
MASS_DOWNLOAD
POSSIBLE_DATA_EXFILTRATION
POSSIBLE_ACCOUNT_TAKEOVER
```

---

## 1. Rule result shape

Each firing writes `rule_results`:

```text
rule_id, event_id, matched, contribution_score, explanation, window_used
```

Rule score aggregation is defined in `risk-engine.md`:

```text
Rule Score = min(sum of contribution scores for the evaluation, 100)
```

---

## 2. RULE-AUTH-001 — Brute force

| Field | Value |
| --- | --- |
| Rule ID | RULE-AUTH-001 |
| Name | Failed login burst |
| Applicable events | `LOGIN_FAILED` |
| Condition | Count of `LOGIN_FAILED` for the same `user_id` **or** the same `source_ip` **>** `BRUTE_FORCE_THRESHOLD` |
| Time window | `BRUTE_FORCE_WINDOW_MINUTES` (default 5) |
| Default threshold | 10 (more than 10 → 11+ matches) |
| Score | 80 contribution; 100 if count ≥ 15 |
| Severity | HIGH |
| Threat | `BRUTE_FORCE` |
| Explanation | Repeated failed authentication in a short window |
| Test example | 15 failures for user 104 within 5 minutes → rule fires (`TC-RULE-001`) |

This is **not** the five-failure authentication lock in `authentication-design.md`.

---

## 3. RULE-AUTH-002 — Unknown device login

| Field | Value |
| --- | --- |
| Rule ID | RULE-AUTH-002 |
| Name | Unknown device |
| Applicable events | `LOGIN_SUCCESS` |
| Condition | `device_id` is absent from the user’s `user_devices` known list |
| Time window | Immediate (that login) |
| Score | 35 |
| Severity | MEDIUM |
| Threat | `SUSPICIOUS_LOGIN` (also ATO correlation input) |
| Explanation | Successful login from a device not previously associated with the user |
| Test example | EMP-104 known device `OFFICE-LAPTOP-104`, login from `UNKNOWN-DEVICE-77` → fire + `UNKNOWN_DEVICE_LOGIN` enrichment |

---

## 4. RULE-AUTH-003 — Off-hours login

| Field | Value |
| --- | --- |
| Rule ID | RULE-AUTH-003 |
| Name | Off-hours login |
| Applicable events | `LOGIN_SUCCESS` |
| Condition | Login local time is outside the user’s `usual_login_start`–`usual_login_end`, or the global `WORKING_HOUR_START`–`WORKING_HOUR_END` if no profile exists |
| Time window | Immediate |
| Score | 30 |
| Severity | MEDIUM |
| Threat | `SUSPICIOUS_LOGIN` |
| Explanation | Successful authentication outside expected working hours |
| Test example | EMP-104 baseline 09:00–18:00, login at 03:00 → fire + `OFF_HOURS_LOGIN` |

Default global hours: `09:00`–`18:00`.

---

## 5. RULE-AUTH-004 — New location login

| Field | Value |
| --- | --- |
| Rule ID | RULE-AUTH-004 |
| Name | New location |
| Applicable events | `LOGIN_SUCCESS` |
| Condition | `location` is not in the user’s `usual_locations` (case-insensitive). `Unknown` counts as new when the user has at least one usual location. |
| Time window | Immediate |
| Score | 30 |
| Severity | MEDIUM |
| Threat | `SUSPICIOUS_LOGIN` |
| Explanation | Successful login from a location not in the behaviour profile |
| Test example | Usual location Pune, login location Mumbai → fire + `NEW_LOCATION_LOGIN` |

---

## 6. RULE-AUTH-005 — Suspicious login combination

| Field | Value |
| --- | --- |
| Rule ID | RULE-AUTH-005 |
| Name | Combined unusual login |
| Applicable events | `LOGIN_SUCCESS` plus enrichments |
| Condition | At least two of: unknown device, off-hours, new location, on the same successful login |
| Time window | Same login correlation |
| Score | 70 |
| Severity | HIGH |
| Threat | `SUSPICIOUS_LOGIN` |
| Explanation | Multiple unusual login factors together |
| Test example | 03:00 + unknown device + Mumbai for EMP-104 → fire |

---

## 7. RULE-ACCESS-001 — Unauthorized admin access

| Field | Value |
| --- | --- |
| Rule ID | RULE-ACCESS-001 |
| Name | Role mismatch on admin resource |
| Applicable events | `ADMIN_ACCESS_ATTEMPT`, `RESTRICTED_RESOURCE_ACCESS` |
| Condition | Caller role does not include the required role for the resource |
| Time window | Immediate |
| Score | 85 |
| Severity | HIGH |
| Threat | `UNAUTHORIZED_ACCESS` |
| Explanation | Principal attempted a resource their role cannot use |
| Test example | `EMPLOYEE` GET `/api/v1/users` → 403, event, rule fire (`TC-RBAC-004`) |

---

## 8. RULE-FILE-001 — Sensitive file access

| Field | Value |
| --- | --- |
| Rule ID | RULE-FILE-001 |
| Name | Confidential or restricted file without permission |
| Applicable events | `FILE_VIEW`, `FILE_DOWNLOAD` |
| Condition | File classification is `CONFIDENTIAL` or `RESTRICTED` **and** the user lacks permission |
| Time window | Immediate |
| Score | 75 |
| Severity | HIGH |
| Threat | `UNAUTHORIZED_ACCESS` and input to `POSSIBLE_DATA_EXFILTRATION` |
| Explanation | Sensitive file access that is not authorised |
| Test example | Employee without permission downloads `CONFIDENTIAL` file → `SENSITIVE_FILE_ACCESS` + rule |

Permitted sensitive access still records `SENSITIVE_FILE_ACCESS` enrichment for monitoring, with a **lower** contribution (15) and does not by itself equal exfiltration.

---

## 9. RULE-FILE-002 — Mass download (hard threshold)

| Field | Value |
| --- | --- |
| Rule ID | RULE-FILE-002 |
| Name | Mass download window |
| Applicable events | `FILE_DOWNLOAD` |
| Condition | Count of downloads for the user **>** `MASS_DOWNLOAD_THRESHOLD` in `MASS_DOWNLOAD_WINDOW_MINUTES` |
| Time window | Default 10 minutes |
| Default threshold | 100 |
| Score | 80; 100 if count ≥ 500 |
| Severity | HIGH |
| Threat | `MASS_DOWNLOAD` |
| Explanation | Download volume exceeded the configured window threshold |
| Test example | 150 downloads in 10 minutes → fire + `MASS_FILE_DOWNLOAD` (`TC-RULE-007`) |

Also compare against behaviour baseline (EMP-104 = 8/day). Baseline deviation is scored in the behaviour module even when the hard threshold is not crossed.

---

## 10. RULE-FILE-003 — Possible data exfiltration

| Field | Value |
| --- | --- |
| Rule ID | RULE-FILE-003 |
| Name | Sensitive mass access |
| Applicable events | `FILE_DOWNLOAD`, `SENSITIVE_FILE_ACCESS` |
| Condition | `CONFIDENTIAL` or `RESTRICTED` downloads in 10 minutes ≥ 50 **or** RULE-FILE-002 fired **and** any sensitive classification is involved |
| Time window | 10 minutes |
| Score | 90 |
| Severity | CRITICAL (contribution; final band still comes from combined risk) |
| Threat | `POSSIBLE_DATA_EXFILTRATION` |
| Explanation | Large or abnormal access involving confidential/restricted files |
| Test example | 650 confidential downloads → fire |

This indicates **possible** exfiltration for the prototype. It does not prove data left the organisation.

---

## 11. RULE-CORR-001 — Possible account takeover

| Field | Value |
| --- | --- |
| Rule ID | RULE-CORR-001 |
| Name | Account-takeover sequence |
| Applicable events | Failed logins, unusual success, admin attempt, abnormal downloads |
| Condition | Within 60 minutes for the same `user_id`: RULE-AUTH-001 matched **and** `LOGIN_SUCCESS` with (unknown device or new location or off-hours) **and** (`ADMIN_ACCESS_ATTEMPT` or `RESTRICTED_RESOURCE_ACCESS`) **and** (RULE-FILE-002 or RULE-FILE-003) |
| Time window | 60 minutes |
| Score | 100 |
| Severity | CRITICAL |
| Threat | `POSSIBLE_ACCOUNT_TAKEOVER` |
| Explanation | Failed-login burst followed by unusual success and privileged or bulk file abuse |
| Test example | Official EMP-104 demo sequence (`TC-INC-006`) |

A single failed login is not account takeover.

---

## 12. User behaviour baseline

Stored on `behaviour_profiles` (per user). Version 1 may seed demo values and update with rolling averages.

| Field | Type | EMP-104 seed |
| --- | --- | --- |
| `usual_login_start` | time | 09:00 |
| `usual_login_end` | time | 18:00 |
| `known_devices` | list (also `user_devices`) | `OFFICE-LAPTOP-104` |
| `usual_locations` | list | `Pune` |
| `average_daily_downloads` | number | 8 |
| `average_downloads_per_hour` | number | 1 |
| `common_resources` | list of paths/file ids | portal file list |
| `average_request_rate` | number | requests per 5 minutes under normal use |

Deviation method (not a second ML model):

| Signal | Behaviour score contribution (0–100 scale later combined) |
| --- | --- |
| Off hours | 40 |
| Unknown device | 35 |
| New location | 35 |
| Downloads > 3× daily average in a day | 50 |
| Downloads > 10× daily average | 80 |
| Resource not in `common_resources` plus sensitive class | 40 |

Behaviour score for the risk engine:

```text
Behaviour Score = min(sum of matched deviation contributions, 100)
```

If the profile is missing, use global configuration hours and treat device/location as unknown-safe only when no history exists (first-seen user: lower weights, do not mark every first login CRITICAL by itself).
