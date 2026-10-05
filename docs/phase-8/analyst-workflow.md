# Phase 8 — Analyst Workflow

Functional SOC pages (not the final dashboard):

```text
/soc/alerts
/soc/alerts/:id
/soc/incidents
/soc/incidents/:id
```

## Roles

| Role | Alerts | Incidents |
| --- | --- | --- |
| SECURITY_ANALYST | read + acknowledge + escalate | investigate |
| ADMIN | full | full |
| AUDITOR | read-only | read-only |
| EMPLOYEE | 403 / access denied | 403 / access denied |

Phase 1 `access-control.md` originally denied the auditor global alert queue. Phase 8 grants **read-only** alert access so auditors can review HIGH/CRITICAL cases without mutation. Incident read-only access matches Phase 1.

## Investigation actions

- Acknowledge alert
- Assign incident
- Change validated status
- Add notes
- Record recommended response actions

Backend RBAC remains the authorization boundary.
