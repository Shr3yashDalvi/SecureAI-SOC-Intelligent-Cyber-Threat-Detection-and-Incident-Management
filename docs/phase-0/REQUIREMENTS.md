# Version 1 Requirements

**Phase:** 0 — frozen requirements. Not an implementation backlog of source code.

Related documents: `EVENT_CATALOG.md`, `THREAT_CATALOG.md`, `ACTORS_AND_RBAC.md`, `FUTURE_SCOPE.md`.

---

## 1. Functional requirements (Version 1)

### FR-1 Authentication and accounts

- Users can authenticate to the demo portal / SOC according to role.
- Passwords must be stored using Argon2 (never plaintext).
- JWT access/refresh strategy will be designed in Phase 1; secrets must come from environment variables.
- Accounts can be locked and unlocked by `ADMIN`.
- Locking must not execute automatically solely because an ML model produced a high score.

### FR-2 Demo company portal (event source)

Employees can:

- log in and log out;
- list permitted files;
- view permitted files;
- download permitted files;
- attempt restricted resources (attempts must still be recorded as events);
- view their own security/account activity.

Administrators can:

- create and manage demo users;
- assign roles;
- upload and manage demo files;
- classify files as `PUBLIC`, `INTERNAL`, `CONFIDENTIAL` or `RESTRICTED`;
- lock and unlock accounts.

The portal is **not** an HR or payroll system.

### FR-3 Security event collection

- Every important portal operation should eventually generate a security event.
- Events use the frozen common schema in `EVENT_CATALOG.md`.
- Version 1 raw event types are limited to that catalogue.

### FR-4 Detection

The system shall use four signals:

1. Random Forest — labelled attack-pattern classification (score 0–100, class, model version).
2. Isolation Forest — anomaly vs normal behaviour; raw score normalized later to 0–100. Isolation Forest does **not** naturally output an attack probability.
3. Cybersecurity rule engine — deterministic detections (see `THREAT_CATALOG.md`).
4. User behaviour analysis — compare current activity with a baseline. Version 1 may use simple statistical / rule-based baselines.

### FR-5 Risk, alerts and incidents

- Combine the four scores with the prototype formula in `RISK_SCORING.md`.
- Apply the event → alert → incident policy in `INCIDENT_WORKFLOW.md`.
- Support the frozen incident statuses and analyst actions.
- Recommend response actions; do not auto-execute critical actions from ML alone.

### FR-6 SOC and reporting

- `SECURITY_ANALYST` can view events, alerts, incidents, explanations and notes.
- `ADMIN` can view all SOC information and manage users/rules/approvals.
- `AUDITOR` can read audit logs, incident history and reports, without operational write privileges unless explicitly required.

### FR-7 Notifications

- FastAPI WebSockets will notify connected SOC clients of new alerts/incidents (implementation in a later phase).
- Frontend consumes WebSockets; it does not compute detections.

---

## 2. Non-functional requirements (Version 1)

| ID | Requirement |
| --- | --- |
| NFR-1 | Local-first deployment using Docker and Docker Compose. Paid cloud is not required. |
| NFR-2 | Input validation on the backend for all external input. |
| NFR-3 | Authorisation is enforced on the backend. Frontend role hiding is not authorisation. |
| NFR-4 | No secrets, tokens or passwords in Git, logs or client source. |
| NFR-5 | Modular detection: rules, ML, behaviour, risk, alerts and incidents remain separable. |
| NFR-6 | ML preprocessing at inference must stay consistent with training. |
| NFR-7 | Prototype risk weights are configurable and must be validated later. |
| NFR-8 | Audit-relevant actions are attributable. |

Exact performance SLAs (events/second, latency) are **not** frozen in Phase 0 and must not be invented.

---

## 3. Out of scope for Version 1

- Network events such as `PORT_SCAN`, `DOS_PATTERN`, packet capture
- Standalone API-security product features listed in `FUTURE_SCOPE.md`
- Kafka streaming, Redis, threat-intelligence feeds
- Automatic model retraining in production
- Multi-tenant SaaS
- Cloud production deployment as a Version 1 requirement
- Blockchain-based tamper-evident audit verification
- AI investigation assistant
- Spring Boot / Java
- Claiming coverage of all cyber attacks

---

## 4. Assumptions (Phase 0)

- The demo organisation and users are synthetic.
- Off-hours for the official demo baseline are 9 AM–6 PM local time for EMP-104; the engine should treat this as a configurable baseline, not a universal law.
- Public datasets (UNSW-NB15, optional CICIDS2017) inform ML research; they will not be blindly concatenated.
- Physical table design and API field lists will be detailed in Phase 1.
