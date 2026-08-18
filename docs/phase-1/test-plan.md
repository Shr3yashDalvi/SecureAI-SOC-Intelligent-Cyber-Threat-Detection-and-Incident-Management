# Test Plan

Tests are specifications for later pytest / HTTPX / Vitest work. They are not executed in Phase 1.

Every case maps to at least one requirement in `traceability.md`.

---

## 1. Template

```text
Test ID
Requirement
Precondition
Input
Steps
Expected result
```

---

## 2. Authentication

### TC-AUTH-001 — Normal login

| | |
| --- | --- |
| Requirement | FR-AUTH-002, FR-AUTH-013 |
| Precondition | EMP-104 active, not locked; known device `OFFICE-LAPTOP-104`; location Pune; time 10:00 |
| Input | Correct email and password |
| Steps | POST `/api/v1/auth/login` |
| Expected | 200 tokens; `LOGIN_SUCCESS`; no HIGH/CRITICAL alert |

### TC-AUTH-002 — Incorrect password

| | |
| --- | --- |
| Requirement | FR-AUTH-013 |
| Precondition | EMP-104 exists |
| Input | Wrong password |
| Steps | POST login |
| Expected | 401 `INVALID_CREDENTIALS`; `LOGIN_FAILED`; generic message |

### TC-AUTH-003 — Logout and logout-all

| | |
| --- | --- |
| Requirement | FR-AUTH-003, FR-AUTH-010 |
| Precondition | Valid session |
| Steps | POST logout; then refresh; POST logout-all with two sessions |
| Expected | Refresh fails after logout; all sessions revoked after logout-all |

### TC-AUTH-004 — Token lifetime

| | |
| --- | --- |
| Requirement | FR-AUTH-004, FR-AUTH-005, FR-AUTH-006 |
| Steps | Use access token after expiry; refresh with valid refresh token |
| Expected | Expired access → 401; refresh issues new access token |

### TC-AUTH-007 — Password change

| | |
| --- | --- |
| Requirement | FR-AUTH-007 |
| Steps | Change password; try old refresh on another device |
| Expected | `PASSWORD_CHANGED`; other sessions revoked |

### TC-AUTH-008 — Authentication lock

| | |
| --- | --- |
| Requirement | FR-AUTH-008, FR-AUTH-012 |
| Input | Five consecutive wrong passwords |
| Expected | Account temporarily locked; `ACCOUNT_LOCKED`; distinct from 10-in-5-min SOC rule |

### TC-AUTH-009 — Admin lock

| | |
| --- | --- |
| Requirement | FR-AUTH-009 |
| Steps | Admin lock; user login; admin unlock |
| Expected | Login blocked while locked; ML score alone never locks |

### TC-AUTH-010 — No public registration

| | |
| --- | --- |
| Requirement | FR-AUTH-001 |
| Steps | Unauthenticated POST `/api/v1/users` |
| Expected | 401 or 403; no user created |

### TC-AUTH-011 — Password hashing

| | |
| --- | --- |
| Requirement | FR-AUTH-011 |
| Steps | Create user; inspect stored row in test DB |
| Expected | Argon2 hash present; plaintext absent; password not in logs |

---

## 3. RBAC

### TC-RBAC-001 — Four roles, one each

| | |
| --- | --- |
| Requirement | FR-RBAC-001, FR-RBAC-002 |
| Expected | Only the four role codes; second role assignment rejected |

### TC-RBAC-002 — 401 vs 403

| | |
| --- | --- |
| Requirement | FR-RBAC-003, FR-RBAC-005 |
| Steps | Call `/api/v1/alerts` with no token; employee token |
| Expected | 401 then 403 even if a hidden UI route is forced |

### TC-RBAC-003 — Matrix sample

| | |
| --- | --- |
| Requirement | FR-RBAC-004 |
| Steps | Auditor POST incident note; employee GET audit |
| Expected | Both 403 |

### TC-RBAC-004 — Employee hits admin API

| | |
| --- | --- |
| Requirement | FR-RBAC-006 |
| Input | EMPLOYEE GET `/api/v1/users` |
| Expected | 403; `ADMIN_ACCESS_ATTEMPT`; `UNAUTHORIZED_ACCESS` detection |

---

## 4. Events

### TC-EVT-001 — Envelope

| | |
| --- | --- |
| Requirement | FR-EVT-001, FR-EVT-002 |
| Expected | Stored event includes `source_ip` and a Version 1 `event_type` |

### TC-EVT-002 — Portal actions emit events

| | |
| --- | --- |
| Requirement | FR-EVT-003, FR-PORTAL-001 |
| Steps | Login, view file, download file, logout |
| Expected | Matching event types stored |

### TC-EVT-003 — Malformed event

| | |
| --- | --- |
| Requirement | FR-EVT-004 |
| Input | Unknown event_type via admin inject |
| Expected | 422; no SAFE risk row |

### TC-EVT-004 — Visibility

| | |
| --- | --- |
| Requirement | FR-EVT-005 |
| Expected | Employee `GET /events` (global) 403; `GET /events/me` own rows only |

### TC-EVT-005 — No spoofing

| | |
| --- | --- |
| Requirement | FR-EVT-006 |
| Steps | Employee POST `/api/v1/events` |
| Expected | 403 |

---

## 5. Rules and behaviour

### TC-RULE-001 — Brute force

| | |
| --- | --- |
| Requirement | FR-DET-001, FR-DET-002 |
| Input | 15 failures within 5 minutes |
| Expected | RULE-AUTH-001; threat `BRUTE_FORCE` |

### TC-RULE-002 — Unknown device

| | |
| --- | --- |
| Expected | Risk increase; `UNKNOWN_DEVICE_LOGIN`; RULE-AUTH-002 |

### TC-RULE-003 — Off-hours

| | |
| --- | --- |
| Input | Successful login 03:00 for EMP-104 |
| Expected | Risk increase; `OFF_HOURS_LOGIN` |

### TC-RULE-004 — New location

| | |
| --- | --- |
| Input | Login location Mumbai, usual Pune |
| Expected | `NEW_LOCATION_LOGIN`; risk increase |

### TC-RULE-005 — Sensitive file

| | |
| --- | --- |
| Requirement | FR-PORTAL-002 |
| Expected | Unauthorised CONFIDENTIAL download → RULE-FILE-001 |

### TC-RULE-006 — Behaviour baseline

| | |
| --- | --- |
| Requirement | FR-DET-003 |
| Expected | Deviation score > 0 when downloads far exceed 8/day |

### TC-RULE-007 — Mass download

| | |
| --- | --- |
| Input | 150 downloads within 10 minutes |
| Expected | `MASS_DOWNLOAD`; `MASS_FILE_DOWNLOAD`; RULE-FILE-002 |

---

## 6. Risk, alerts, incidents

### TC-RISK-001 — Formula and bands

| | |
| --- | --- |
| Requirement | FR-RISK-001–004 |
| Input | ML 92, anomaly 88, rules 100, behaviour 85 |
| Expected | Final 91.95; display 92; CRITICAL |

### TC-RISK-002 — ML contracts

| | |
| --- | --- |
| Requirement | FR-DET-004, FR-DET-005 |
| Expected | RF probability not labelled accuracy; IF raw score not labelled attack probability |

### TC-RISK-003 — ML unavailable

| | |
| --- | --- |
| Requirement | FR-DET-006, FR-RISK-005 |
| Precondition | Artifact paths empty |
| Expected | Event stored; rules run; status UNAVAILABLE; not auto SAFE; warning created |

### TC-ALT-001 — Policy

| | |
| --- | --- |
| Requirement | FR-ALT-001 |
| Expected | SAFE/LOW no alert; MEDIUM suspicious; HIGH alert; CRITICAL alert+incident |

### TC-ALT-002 — Acknowledge

| | |
| --- | --- |
| Requirement | FR-ALT-002, FR-ALT-003, FR-ALT-004 |
| Expected | Status ACKNOWLEDGED; audit `ALERT_ACKNOWLEDGED` |

### TC-ALT-003 — Escalate HIGH

| | |
| --- | --- |
| Requirement | FR-ALT-005 |
| Expected | Incident created; alert ESCALATED |

### TC-INC-001 — Illegal transition

| | |
| --- | --- |
| Requirement | FR-INC-001 |
| Steps | NEW → CLOSED |
| Expected | 409 `INVALID_TRANSITION` |

### TC-INC-002 — Happy path

| | |
| --- | --- |
| Requirement | FR-INC-002 |
| Expected | Assign, note, confirm, contain, resolve, close |

### TC-INC-003 — Detail payload

| | |
| --- | --- |
| Requirement | FR-INC-003, FR-DET-007 |
| Expected | Related events, scores, rules, ML block present or marked unavailable |

### TC-INC-004 — Response approval

| | |
| --- | --- |
| Requirement | FR-INC-004 |
| Expected | LOCK_ACCOUNT not executed from ML alone; admin approve or simulate |

### TC-INC-005 — Auditor read-only

| | |
| --- | --- |
| Requirement | FR-INC-005 |
| Expected | GET allowed; POST notes 403 |

### TC-INC-006 — Official ATO scenario

| | |
| --- | --- |
| Precondition | EMP-104 baseline (Pune, 09:00–18:00, OFFICE-LAPTOP-104, 8 downloads/day) |
| Input | 18 failed logins; success at 03:00; unknown device; new location; admin access attempt; 650 confidential downloads |
| Expected | Rules including brute force, suspicious login, unauthorized access, mass download, possible exfiltration, possible ATO; combined risk HIGH or CRITICAL **if scores support it**; alert; incident if CRITICAL; no hard-coded 94 |

---

## 7. Audit, dashboard, reports

### TC-AUD-001 — Audit write/read

| | |
| --- | --- |
| Requirement | FR-AUD-001, FR-AUD-002 |
| Expected | Listed actions create rows; no delete API |

### TC-AUD-002 — Audit RBAC

| | |
| --- | --- |
| Requirement | FR-AUD-003 |
| Expected | Analyst global audit 403; auditor 200 |

### TC-DASH-001 — Cards and charts

| | |
| --- | --- |
| Requirement | FR-DASH-001, FR-DASH-002 |
| Expected | Summary and chart endpoints return counts |

### TC-DASH-002 — No fake metrics

| | |
| --- | --- |
| Requirement | FR-DASH-003 |
| Expected | UI/API do not include invented accuracy |

### TC-REP-001 — Reports access

| | |
| --- | --- |
| Requirement | FR-REP-001 |
| Expected | Analyst, admin, auditor can GET reports |
