# API Contract Overview

**Phase:** 0 — namespace freeze and likely operations only.  
**Do not implement these routes in Phase 0.** No OpenAPI server is generated here.

All Version 1 HTTP APIs are served by **FastAPI** under `/api/v1`.  
The React app is a client of these APIs. It does not define a parallel Java API.

Authorisation is enforced per route on the backend. See `ACTORS_AND_RBAC.md`.

---

## 1. Namespaces (frozen)

```text
/api/v1/auth/*
/api/v1/users/*
/api/v1/files/*
/api/v1/events/*
/api/v1/rules/*
/api/v1/alerts/*
/api/v1/incidents/*
/api/v1/audit/*
/api/v1/dashboard/*
/api/v1/reports/*
```

WebSocket endpoints will be specified in Phase 1 (conceptual: SOC notification channel). They are not REST namespaces above.

---

## 2. Likely operations (not a final OpenAPI spec)

### `/api/v1/auth/*`

- Login, logout, refresh token (JWT strategy detailed in Phase 1)
- Change password
- Current session / me

### `/api/v1/users/*`

- Admin: create, list, update demo users
- Admin: assign roles
- Admin: lock / unlock accounts
- Employee: read own profile/activity as permitted

### `/api/v1/files/*`

- List permitted files
- View / download permitted files
- Restricted resource attempts still recorded
- Admin: upload/manage demo files and classification (`PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED`)

### `/api/v1/events/*`

- Ingest or persist security events from the portal pipeline (internal)
- Analyst/Admin: query events, filter by user, type, time, risk

### `/api/v1/rules/*`

- Admin: list/create/update detection rules and thresholds
- Analyst: read rule definitions and triggered rule results

### `/api/v1/alerts/*`

- List/get alerts
- Acknowledge or assign as later design allows
- Link to source events and risk assessment

### `/api/v1/incidents/*`

- List/get incidents
- Assign, add notes, change status along frozen paths
- Mark false positive
- Recommend response; request Admin approval
- View related events, risk breakdown, rules, ML output

### `/api/v1/audit/*`

- Auditor/Admin: read audit logs
- Filter by actor, action, time

### `/api/v1/dashboard/*`

- Aggregated SOC counts (events, alerts, incidents by band)
- Feeds the React dashboard; no detection math in the client

### `/api/v1/reports/*`

- Auditor/Admin/Analyst: incident history and summary reports
- Export format decided in Phase 1

---

## 3. Design constraints

- Version these as `v1`; do not invent extra public versions in Phase 0.
- Validate all external input with Pydantic on the backend.
- Never return password hashes, JWT secrets, or raw `.env` values.
- Frontend role is not an API argument that grants power.

Exact paths, verbs and schemas are Phase 1 work.
