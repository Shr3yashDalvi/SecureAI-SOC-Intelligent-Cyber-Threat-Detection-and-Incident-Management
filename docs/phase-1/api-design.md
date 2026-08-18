# API Design

Prefix: `/api/v1`. FastAPI only. JSON request/response examples are contracts, not implemented routes.

Common list query parameters:

```text
page          default 1
page_size     default 20, max 100
sort          default -created_at
search        optional string
date_from     ISO-8601
date_to       ISO-8601
```

List envelope:

```json
{
  "items": [],
  "page": 1,
  "page_size": 20,
  "total": 0
}
```

Errors: `error-handling.md`. Auth: Bearer access token unless noted.

---

## 1. Authentication

### POST /api/v1/auth/login

Role: public.

Request:

```json
{ "email": "emp104@demo.local", "password": "<plain>" }
```

Response 200: tokens + user object (`authentication-design.md`).

Errors: 401 `INVALID_CREDENTIALS`, 401/423 `ACCOUNT_LOCKED`, 403 `ACCOUNT_DISABLED`.

Side effects: `LOGIN_SUCCESS` or `LOGIN_FAILED`.

### POST /api/v1/auth/refresh

Role: public with refresh token.

Request: `{ "refresh_token": "<opaque>" }`

Response 200: new access token + rotated refresh token.

Errors: 401 `INVALID_REFRESH_TOKEN`.

### POST /api/v1/auth/logout

Role: any authenticated.

Request: `{ "refresh_token": "<opaque>" }` optional if session derived from JWT `sid`.

Response 204.

### POST /api/v1/auth/logout-all

Role: any authenticated (self).

Response 204. Revokes all of the caller’s sessions.

### POST /api/v1/auth/change-password

Role: any authenticated.

Request: `{ "current_password": "...", "new_password": "..." }`

Response 204. Errors: 401 `INVALID_CREDENTIALS`, 422 validation.

### GET /api/v1/auth/me

Role: any authenticated.

Response: user profile without `password_hash`.

---

## 2. Users

### GET /api/v1/users

Role: `ADMIN`. Filters: `role`, `is_locked`, `search`.

### POST /api/v1/users

Role: `ADMIN`.

Request: `{ "name", "email", "password", "role", "employee_code" }`

Response 201. Error 409 if email exists.

### GET /api/v1/users/{id}

Role: `ADMIN`, or self for own id.

### PATCH /api/v1/users/{id}

Role: `ADMIN` (role, active). Self may patch name only.

### POST /api/v1/users/{id}/lock

Role: `ADMIN`. Records `ACCOUNT_LOCKED`.

### POST /api/v1/users/{id}/unlock

Role: `ADMIN`. Records `ACCOUNT_UNLOCKED`.

---

## 3. Files

### GET /api/v1/files

Role: portal users (`EMPLOYEE`, `SECURITY_ANALYST`, `ADMIN`). Returns files the caller may view.

### POST /api/v1/files

Role: `ADMIN`. Multipart upload + `classification`.

### GET /api/v1/files/{id}

Role: permitted viewer. Records `FILE_VIEW`. 403 still records attempt when applicable.

### GET /api/v1/files/{id}/download

Role: permitted downloader. Records `FILE_DOWNLOAD`. 403 records attempt.

---

## 4. Events

### POST /api/v1/events

Role: `ADMIN` (demo injection only). Body: event envelope without server-owned `event_id` unless unique.

Normal portal actions create events internally; employees cannot spoof events.

### GET /api/v1/events

Role: `SECURITY_ANALYST`, `ADMIN`.

Filters: `event_type`, `user_id`, `risk_level`, `source_ip`, plus pagination dates.

### GET /api/v1/events/me

Role: any authenticated. Own events only.

### GET /api/v1/events/{id}

Role: `SECURITY_ANALYST`, `ADMIN`, or owner of the event.

---

## 5. Rules

Phase 0 namespace `/api/v1/rules/*` remains.

### GET /api/v1/rules

Role: `ADMIN` write-capable list; `SECURITY_ANALYST` read.

### POST /api/v1/rules

Role: `ADMIN`.

### GET /api/v1/rules/{id}

Role: `ADMIN`, `SECURITY_ANALYST`.

### PATCH /api/v1/rules/{id}

Role: `ADMIN`. Audits `RULE_CHANGED`.

---

## 6. Alerts

### GET /api/v1/alerts

Role: `SECURITY_ANALYST`, `ADMIN`.

Filters: `severity`, `status`, `threat_type`, dates, `user_id`.

### GET /api/v1/alerts/{id}

Role: `SECURITY_ANALYST`, `ADMIN`.

### PATCH /api/v1/alerts/{id}

Role: `SECURITY_ANALYST`, `ADMIN`.

Request: `{ "status": "ACKNOWLEDGED" | "CLOSED" | "ESCALATED" }`

---

## 7. Incidents

### GET /api/v1/incidents

Role: `SECURITY_ANALYST`, `ADMIN`, `AUDITOR` (read).

Filters: `status`, `severity`, `assigned_to`, `threat_type`, dates.

### GET /api/v1/incidents/{id}

Same roles. Includes risk breakdown, related events, rules, ML block, notes, actions.

### POST /api/v1/incidents/{id}/assign

Role: `SECURITY_ANALYST`, `ADMIN`. Body: `{ "assigned_to": 12 }`.

### POST /api/v1/incidents/{id}/notes

Role: `SECURITY_ANALYST`, `ADMIN`. Body: `{ "body": "..." }`.

### POST /api/v1/incidents/{id}/actions

Role: `SECURITY_ANALYST`, `ADMIN`. Body: `{ "action_type": "LOCK_ACCOUNT" }` → status `RECOMMENDED`.

Admin may include `{ "approve": true, "simulate": true }`.

### POST /api/v1/incidents/{id}/resolve

Role: `SECURITY_ANALYST`, `ADMIN`. Valid only from `CONTAINED`.

### POST /api/v1/incidents/{id}/false-positive

Role: `SECURITY_ANALYST`, `ADMIN`. Valid from `UNDER_INVESTIGATION`.

### POST /api/v1/incidents/{id}/status

Role: `SECURITY_ANALYST`, `ADMIN`. Body: `{ "status": "UNDER_INVESTIGATION" }`. Rejects illegal transitions with 409.

---

## 8. Audit, dashboard, reports

### GET /api/v1/audit

Role: `ADMIN`, `AUDITOR`. Filters: `actor_id`, `action`, dates, `search`.

### GET /api/v1/dashboard/summary

Role: `SECURITY_ANALYST`, `ADMIN`, `AUDITOR` (read).

Cards: total events, suspicious events, critical alerts, open incidents, resolved incidents.

### GET /api/v1/dashboard/threat-trends

Time series of threat types. No accuracy metrics.

### GET /api/v1/dashboard/risk-distribution

Counts per SAFE/LOW/MEDIUM/HIGH/CRITICAL.

### GET /api/v1/dashboard/incident-status

Counts per incident status.

### GET /api/v1/dashboard/suspicious-users

Top users by recent HIGH/CRITICAL scores.

### GET /api/v1/reports/security-summary

Role: `SECURITY_ANALYST`, `ADMIN`, `AUDITOR`. Date range required.

### GET /api/v1/reports/incidents

Role: same. Incident listing export JSON (CSV optional later).

---

## 9. WebSocket (design only)

```text
WS /api/v1/ws/notifications
```

Role: `SECURITY_ANALYST`, `ADMIN`. Auth via token query or first message. Pushes `ALERT_CREATED`, `INCIDENT_CREATED`, `DETECTOR_UNAVAILABLE`. Not a substitute for REST.

---

## 10. Error mapping

| Situation | Status |
| --- | --- |
| Validation | 422 |
| Bad credentials | 401 |
| Forbidden | 403 |
| Missing entity | 404 |
| Duplicate email / illegal state | 409 |
| Auth lock (optional distinct) | 401 with `ACCOUNT_LOCKED` |
| Login flood (optional) | 429 |
| Database down | 503 |
| Unhandled | 500 without traceback |
