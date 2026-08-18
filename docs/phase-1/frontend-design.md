# Frontend Design

React + TypeScript + Vite + Material UI. Axios talks only to FastAPI. React Hook Form + Zod for forms. Recharts for dashboards. React Router for routes.

Business logic (detection, risk, RBAC) is not implemented in the browser.

---

## 1. Routes

### Authentication

| Path | Purpose | Roles |
| --- | --- | --- |
| `/login` | Sign in | Public |

### Employee portal

| Path | Purpose | Roles |
| --- | --- | --- |
| `/employee` | Portal home | `EMPLOYEE`, `ADMIN` |
| `/employee/files` | List/view/download files | `EMPLOYEE`, `ADMIN` |
| `/employee/activity` | Own security activity | Authenticated (own data) |

### SOC

| Path | Purpose | Roles |
| --- | --- | --- |
| `/dashboard` | SOC overview | Analyst, Admin; Auditor read-only |
| `/events` | Event list | Analyst, Admin |
| `/events/:id` | Event detail | Analyst, Admin, owner |
| `/alerts` | Alert queue | Analyst, Admin |
| `/alerts/:id` | Alert detail | Analyst, Admin |
| `/incidents` | Incident list | Analyst, Admin, Auditor read |
| `/incidents/:id` | Incident workspace | Analyst, Admin, Auditor read |

### Administration

| Path | Purpose | Roles |
| --- | --- | --- |
| `/admin/users` | Create/manage users and roles | Admin |
| `/admin/rules` | Detection rule thresholds | Admin |
| `/admin/files` | Upload/classify demo files | Admin |

### Monitoring

| Path | Purpose | Roles |
| --- | --- | --- |
| `/audit-logs` | Governance audit search | Admin, Auditor |
| `/reports` | Summary and incident reports | Analyst, Admin, Auditor |
| `/model-monitoring` | Model version status, not fake accuracy | Analyst, Admin, Auditor |

Unknown routes: 404 page. Forbidden routes: redirect to `/login` or a 403 page after auth.

---

## 2. Screen contracts

Each screen: purpose, roles, data, actions, APIs, loading, empty, error.

### `/login`

- Purpose: authenticate.
- Data: email, password.
- Actions: submit.
- API: `POST /api/v1/auth/login`.
- Loading: disable submit.
- Empty: n/a.
- Error: `INVALID_CREDENTIALS`, `ACCOUNT_LOCKED` message from API. No stack traces.

### `/employee`

- Purpose: demo portal landing.
- Data: user name, shortcuts to files and activity.
- API: `GET /api/v1/auth/me`.

### `/employee/files`

- Purpose: list permitted files; view/download.
- Actions: view, download.
- API: `GET /api/v1/files`, `GET /api/v1/files/{id}`, `GET /api/v1/files/{id}/download`.
- Empty: “No files available.”
- Error: 403 toast if restricted; event still recorded server-side.

### `/employee/activity`

- Purpose: own events.
- API: `GET /api/v1/events/me`.
- Empty: “No activity yet.”

### `/dashboard`

- Purpose: SOC situational overview.
- Cards: total events, suspicious events, critical alerts, open incidents, resolved incidents.
- Charts: threats over time; risk distribution; threats by category; failed login trend; incident status; suspicious users; suspicious IPs.
- API: dashboard endpoints.
- Loading: skeleton cards.
- Empty: zeros with “No data in range.”
- Error: retry banner.
- Do not show invented model performance numbers.

### `/events` and `/events/:id`

- List filters: event type, user, risk level, source IP, dates.
- Detail: envelope, metadata, risk breakdown if scored.
- API: `GET /api/v1/events`, `GET /api/v1/events/{id}`.

### `/alerts` and `/alerts/:id`

- Filters: severity, status, threat type.
- Actions: acknowledge, close, escalate.
- API: alert GET/PATCH.

### `/incidents` and `/incidents/:id`

Header: incident id, threat, severity, status, assigned analyst.

Body:

```text
Risk breakdown (ML, anomaly, rule, behaviour)
Related events
Triggered rules
ML explanation
Investigation notes
Response actions
Audit timeline
```

Actions: assign, add note, status transitions, false positive, recommend action, resolve.

API: incident endpoints.

Auditor: all read-only; hide mutating buttons.

Loading: section skeletons. Empty notes: “No notes yet.” Error: inline alert.

### `/admin/users`

- Create user, assign role, lock/unlock.
- API: users POST/PATCH/lock/unlock.
- Never display password hashes.

### `/admin/rules`

- Enable/disable, edit thresholds.
- API: rules GET/PATCH.

### `/admin/files`

- Upload, classification.
- API: files POST.

### `/audit-logs`

- Filters: actor, action, dates.
- API: `GET /api/v1/audit`.

### `/reports`

- Security summary and incident report.
- API: reports GET.

### `/model-monitoring`

- Active `model_versions` and `UNAVAILABLE` warnings.
- Metrics tables only if real `model_metrics` rows exist.

---

## 3. Global UX

- Readable severity chips: SAFE, LOW, MEDIUM, HIGH, CRITICAL.
- Axios interceptor: 401 → login; 403 → forbidden page; 503 → “Service unavailable.”
- WebSocket client on SOC pages for new alert/incident toasts.
- No PostgreSQL connection strings in frontend env except API base URL.
