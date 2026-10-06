# RBAC Validation

Live PostgreSQL users:

| Role | Allowed | Denied |
| --- | --- | --- |
| EMPLOYEE | portal files, home, activity, account | dashboard, alerts, incidents, admin users |
| SECURITY_ANALYST | SOC dashboard, alerts, incidents, ML status, investigation | admin user management |
| ADMIN | admin users, dashboard, system-appropriate SOC | — |
| AUDITOR | dashboard (read), audit, incident/alert read | notes, status changes, response actions |

Unauthenticated dashboard access returns **401**. Employee dashboard access returns **403**.
