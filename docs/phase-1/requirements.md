# Version 1 Requirements

Phase 1 specifies testable behaviour for SecureAI SOC before implementation. Scope remains the Phase 0 freeze: authentication, access-control and file-activity events from the demo company portal.

This document does not claim that the software is implemented.

Related design: `authentication-design.md`, `access-control.md`, `event-model.md`, `detection-rules.md`, `ml-contract.md`, `risk-engine.md`, `alert-design.md`, `incident-design.md`, `audit-design.md`, `test-plan.md`, `traceability.md`.

---

## 1. Relationship to Phase 0

Phase 0 froze product scope. Phase 1 defines contracts.

Resolved interpretations (do not treat these as scope expansions):

| Topic | Phase 0 | Phase 1 decision |
| --- | --- | --- |
| Source address field | `ip_address` | Canonical field name is `source_ip`. Same meaning as Phase 0 `ip_address`. |
| Enrichment events | Undecided storage | Raw action events are always stored. Context labels such as `OFF_HOURS_LOGIN` are stored as additional event rows with `metadata.parent_event_id`. |
| `login_history` / `file_access_events` | Table or projection | Physical tables with a foreign key to `security_events`. |
| Implementation ownership | Four presentation owners | Academic team remains four members. The codebase is maintained as a single-developer repository. |
| Threat identifiers | Prose names | Stable codes: `BRUTE_FORCE`, `SUSPICIOUS_LOGIN`, `UNAUTHORIZED_ACCESS`, `MASS_DOWNLOAD`, `POSSIBLE_DATA_EXFILTRATION`, `POSSIBLE_ACCOUNT_TAKEOVER`. |

---

## 2. Domain terms

| Term | Meaning | Example |
| --- | --- | --- |
| Event | Something that happened | `LOGIN_FAILED` |
| Threat | Suspicious interpretation of one or more events | Fifteen `LOGIN_FAILED` events in five minutes → `BRUTE_FORCE` |
| Alert | Notification when combined risk reaches HIGH or CRITICAL | Alert row for risk 82 |
| Incident | Case for serious activity that needs investigation | Auto-created when risk is CRITICAL |

Do not create an incident for every stored event.

---

## 3. Functional requirements — authentication

| ID | Requirement | Test |
| --- | --- | --- |
| FR-AUTH-001 | There is no public self-registration. Only `ADMIN` creates user accounts. | TC-AUTH-010 |
| FR-AUTH-002 | A user logs in with email and password. Success creates a session and returns tokens. | TC-AUTH-001 |
| FR-AUTH-003 | Logout revokes the current refresh session. The access token is rejected after expiry; the refresh token cannot mint new access tokens. | TC-AUTH-003 |
| FR-AUTH-004 | Access tokens are JWTs with a default lifetime of 30 minutes (`ACCESS_TOKEN_EXPIRE_MINUTES`). | TC-AUTH-004 |
| FR-AUTH-005 | Refresh tokens have a default lifetime of 7 days (`REFRESH_TOKEN_EXPIRE_DAYS`) and are stored hashed on `user_sessions`. | TC-AUTH-004 |
| FR-AUTH-006 | Expired access tokens return 401. A valid refresh token issues a new access token. | TC-AUTH-004 |
| FR-AUTH-007 | An authenticated user can change password by supplying the current password. All other sessions are revoked. A `PASSWORD_CHANGED` event is recorded. | TC-AUTH-007 |
| FR-AUTH-008 | Authentication protection: five consecutive failed passwords for the same existing account (`ACCOUNT_LOCK_THRESHOLD`) create a temporary lock (`ACCOUNT_LOCK_DURATION_MINUTES`). This is not the SOC brute-force rule. | TC-AUTH-008 |
| FR-AUTH-009 | `ADMIN` can lock or unlock an account. SOC detection must not lock an account solely because a model score is high. | TC-AUTH-009 |
| FR-AUTH-010 | The user can revoke all of their sessions (logout all devices). `ADMIN` can revoke a user’s sessions as a response action after approval or simulation. | TC-AUTH-003 |
| FR-AUTH-011 | Passwords are hashed with Argon2 before storage. Plaintext passwords are never stored or logged. | TC-AUTH-011 |
| FR-AUTH-012 | Inactive or locked accounts cannot obtain tokens. Locked login attempts still record `LOGIN_FAILED` or a lock-specific audit, without revealing other users’ data. | TC-AUTH-008 |
| FR-AUTH-013 | Successful login records `LOGIN_SUCCESS`. Failed login records `LOGIN_FAILED`. | TC-AUTH-001, TC-AUTH-002 |

---

## 4. Functional requirements — RBAC

| ID | Requirement | Test |
| --- | --- | --- |
| FR-RBAC-001 | Version 1 roles are exactly `EMPLOYEE`, `SECURITY_ANALYST`, `ADMIN`, `AUDITOR`. | TC-RBAC-001 |
| FR-RBAC-002 | Each user has exactly one role. | TC-RBAC-001 |
| FR-RBAC-003 | Missing or invalid authentication returns 401. Authenticated but forbidden access returns 403. | TC-RBAC-002 |
| FR-RBAC-004 | Permissions follow the matrix in `access-control.md`. | TC-RBAC-003 |
| FR-RBAC-005 | Hiding a React menu is not authorisation. Every protected route is enforced in FastAPI. | TC-RBAC-002 |
| FR-RBAC-006 | An `EMPLOYEE` who requests an admin-only resource receives 403 and an `ADMIN_ACCESS_ATTEMPT` event. | TC-RBAC-004 |

---

## 5. Functional requirements — events

| ID | Requirement | Test |
| --- | --- | --- |
| FR-EVT-001 | Events use the envelope in `event-model.md`, including `event_id`, `user_id`, `event_type`, `timestamp`, `source_ip`, `device_id`, `location`, `resource`, `metadata`. | TC-EVT-001 |
| FR-EVT-002 | Live Version 1 `event_type` values are limited to the Phase 0 catalogue. | TC-EVT-001 |
| FR-EVT-003 | Login, logout, file view, file download, restricted-resource attempts, role changes, password changes and account lock/unlock each produce security events. | TC-EVT-002 |
| FR-EVT-004 | Events are validated and stored before detection. A malformed event is rejected and is not treated as SAFE. | TC-EVT-003 |
| FR-EVT-005 | `SECURITY_ANALYST` and `ADMIN` can list and filter all events. `EMPLOYEE` can list only their own activity. | TC-EVT-004 |
| FR-EVT-006 | Clients cannot spoof arbitrary SOC events. Portal actions create events inside FastAPI. `POST /api/v1/events` is restricted to `ADMIN` for controlled demo injection. | TC-EVT-005 |

---

## 6. Functional requirements — detection

| ID | Requirement | Test |
| --- | --- | --- |
| FR-DET-001 | Version 1 detects only `BRUTE_FORCE`, `SUSPICIOUS_LOGIN`, `UNAUTHORIZED_ACCESS`, `MASS_DOWNLOAD`, `POSSIBLE_DATA_EXFILTRATION`, `POSSIBLE_ACCOUNT_TAKEOVER`. | TC-RULE-001 |
| FR-DET-002 | The rule engine evaluates the rules in `detection-rules.md`. Thresholds are configurable. | TC-RULE-001 |
| FR-DET-003 | User behaviour uses profile baselines (hours, devices, locations, download rates, common resources), with simple statistical or rule-based deviation. No extra ML model is required. | TC-RULE-006 |
| FR-DET-004 | Random Forest, when loaded, returns class, probability, `ml_score` 0–100 and `model_version`. Probability is not accuracy. | TC-RISK-002 |
| FR-DET-005 | Isolation Forest, when loaded, returns raw anomaly output plus `normalized_anomaly_risk` 0–100. It does not output attack probability. | TC-RISK-002 |
| FR-DET-006 | If models cannot load, the event is not auto-classified SAFE. Rules and behaviour still run. ML status is `UNAVAILABLE`. Partial risk is calculated as in `risk-engine.md`. A system warning is recorded. | TC-RISK-003 |
| FR-DET-007 | SHAP explanations are a later display contract. They are not required to open alerts or incidents. | TC-INC-003 |

---

## 7. Functional requirements — risk

| ID | Requirement | Test |
| --- | --- | --- |
| FR-RISK-001 | Combined risk uses the prototype weighted sum in `risk-engine.md`. Weights are configurable and are not industry standards. | TC-RISK-001 |
| FR-RISK-002 | Each contributing score is normalized to 0–100 before combination. | TC-RISK-001 |
| FR-RISK-003 | Bands: 0–25 SAFE, 26–50 LOW, 51–75 MEDIUM, 76–90 HIGH, 91–100 CRITICAL. | TC-RISK-001 |
| FR-RISK-004 | Display score is the combined value rounded to the nearest integer. | TC-RISK-001 |
| FR-RISK-005 | Missing detectors do not contribute a silent 0 that forces SAFE. | TC-RISK-003 |

---

## 8. Functional requirements — alerts

| ID | Requirement | Test |
| --- | --- | --- |
| FR-ALT-001 | SAFE and LOW: store the event. MEDIUM: store and mark suspicious. HIGH: create an alert. CRITICAL: create an alert and an incident. | TC-ALT-001 |
| FR-ALT-002 | Alert records include the fields in `alert-design.md`. | TC-ALT-002 |
| FR-ALT-003 | Alert statuses are `NEW`, `ACKNOWLEDGED`, `ESCALATED`, `CLOSED`. | TC-ALT-002 |
| FR-ALT-004 | `SECURITY_ANALYST` and `ADMIN` can acknowledge alerts. | TC-ALT-002 |
| FR-ALT-005 | A HIGH alert may be escalated to an incident by `SECURITY_ANALYST` or `ADMIN`. CRITICAL already has an incident. | TC-ALT-003 |

---

## 9. Functional requirements — incidents

| ID | Requirement | Test |
| --- | --- | --- |
| FR-INC-001 | Incident statuses and legal transitions follow `incident-design.md`. Illegal transitions return 409. | TC-INC-001 |
| FR-INC-002 | Analysts can assign, add notes, mark false positive, recommend response actions and resolve incidents. | TC-INC-002 |
| FR-INC-003 | Incident detail shows related events, risk breakdown, triggered rules and ML output when available. | TC-INC-003 |
| FR-INC-004 | Response actions `LOCK_ACCOUNT`, `REVOKE_SESSIONS`, `FORCE_PASSWORD_RESET`, `BLOCK_IP`, `RESTRICT_FILE_ACCESS`, `ESCALATE_INCIDENT` require `ADMIN` approval or safe simulation. They must not execute from an ML score alone. | TC-INC-004 |
| FR-INC-005 | `AUDITOR` can read incident history and cannot change status. | TC-INC-005 |

---

## 10. Functional requirements — audit

| ID | Requirement | Test |
| --- | --- | --- |
| FR-AUD-001 | The actions listed in `audit-design.md` write `audit_logs` rows. | TC-AUD-001 |
| FR-AUD-002 | Audit logs are separate from application debug logs. Version 1 has no delete/update API for audit rows. | TC-AUD-001 |
| FR-AUD-003 | `AUDITOR` and `ADMIN` can query audit logs. `SECURITY_ANALYST` sees an incident-scoped timeline, not the global audit search. | TC-AUD-002 |

---

## 11. Functional requirements — dashboard and reports

| ID | Requirement | Test |
| --- | --- | --- |
| FR-DASH-001 | SOC dashboard cards: total events, suspicious events, critical alerts, open incidents, resolved incidents. | TC-DASH-001 |
| FR-DASH-002 | Dashboard charts: threats over time, risk distribution, threats by category, failed-login trend, incident status, suspicious users, suspicious IPs. | TC-DASH-001 |
| FR-DASH-003 | Dashboard and reports must not display invented model accuracy. | TC-DASH-002 |
| FR-REP-001 | Security summary and incident reports are available to `ADMIN`, `AUDITOR` and `SECURITY_ANALYST`. | TC-REP-001 |
| FR-PORTAL-001 | The employee portal lists, views and downloads permitted files and records the corresponding events. | TC-EVT-002 |
| FR-PORTAL-002 | Files have classification `PUBLIC`, `INTERNAL`, `CONFIDENTIAL` or `RESTRICTED`. | TC-RULE-005 |

---

## 12. Non-functional requirements

### Security

| ID | Requirement |
| --- | --- |
| NFR-SEC-001 | No plaintext passwords in the database, logs, API responses or Git. |
| NFR-SEC-002 | Secrets (`JWT_SECRET`, database credentials) live in environment variables, not source control. |
| NFR-SEC-003 | Authorisation is enforced in FastAPI. |
| NFR-SEC-004 | All external input is validated (Pydantic / Zod on the client for UX only). |
| NFR-SEC-005 | Passwords, tokens and hashes are not written to application logs. |
| NFR-SEC-006 | Critical changes are audited. |

### Maintainability

| ID | Requirement |
| --- | --- |
| NFR-MAINT-001 | FastAPI is modular: auth, users, files, events, rules, detection, risk, alerts, incidents, audit, notifications. |
| NFR-MAINT-002 | React never opens PostgreSQL. Persistence stays behind FastAPI services. |
| NFR-MAINT-003 | ML preprocessing at inference matches training. |

### Reliability

| ID | Requirement |
| --- | --- |
| NFR-REL-001 | Database failure: API returns 503. In-flight writes are not silently marked SAFE. |
| NFR-REL-002 | Malformed events return 422 and are not stored as successful detections. |
| NFR-REL-003 | Missing ML models follow FR-DET-006. |
| NFR-REL-004 | Unexpected processing errors are logged internally, return 500 without stack traces, and leave a failed-processing marker on the event when an event id exists. |

### Usability

| ID | Requirement |
| --- | --- |
| NFR-USE-001 | Severity uses the labels SAFE, LOW, MEDIUM, HIGH, CRITICAL. |
| NFR-USE-002 | API errors use the envelope in `error-handling.md`. |
| NFR-USE-003 | Incident states are shown with the frozen status names. |

### Privacy

| ID | Requirement |
| --- | --- |
| NFR-PRIV-001 | Collect only data needed for portal operation and security monitoring (identity, session, device, coarse location, resource, file classification, timestamps). |
| NFR-PRIV-002 | Do not collect HR, payroll or unrelated personal content. |

### Performance (prototype only)

| ID | Requirement |
| --- | --- |
| NFR-PERF-001 | Designed for a local demo: a small set of users and interactive portal actions on a developer machine. |
| NFR-PERF-002 | A single portal action should finish persistence and rule evaluation within a few seconds locally. |
| NFR-PERF-003 | Do not claim enterprise events-per-second capacity. |

---

## 13. Out of scope (Version 1)

Kafka, Redis, blockchain audit, threat-intelligence feeds, automatic retraining, multi-tenant SaaS, paid cloud scaling, deep packet inspection, advanced network monitoring, AI investigation assistant, Spring Boot / Java.

See `docs/phase-0/FUTURE_SCOPE.md`.
