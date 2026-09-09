# Phase 4 — Portal Overview

Phase 4 adds the employee-facing company portal that produces security events for later detection.

```text
Employee Action → Security Event
```

Detection, ML, risk, alerts and incidents are **not** implemented in this phase.

## Surfaces

| Route | Purpose |
| --- | --- |
| `/login` | JWT login (Phase 3) |
| `/employee` | Portal home |
| `/employee/files` | Browse / view / download / attempt files |
| `/employee/activity` | Own portal activity (not SOC events) |
| `/system-status` | Health connectivity page |

## APIs

| Endpoint | Role |
| --- | --- |
| `GET /api/v1/files` | Authenticated portal users |
| `GET /api/v1/files/{id}` | Permission-checked view + `FILE_VIEW` |
| `GET /api/v1/files/{id}/download` | Permission-checked download + `FILE_DOWNLOAD` |
| `POST/PATCH /api/v1/files` | `ADMIN` metadata management |
| `GET /api/v1/portal/me` | Current portal profile |
| `GET /api/v1/portal/activity` | Own activity events |
| `GET /api/v1/admin/probe` | Admin-only; records `ADMIN_ACCESS_ATTEMPT` on denial |

## Live database

Live PostgreSQL migration verification may still be **PENDING** on developer machines where `secureai` credentials fail.
