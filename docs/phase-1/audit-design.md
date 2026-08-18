# Audit Design

Audit logs record security-relevant activity for investigators and auditors. They are **not** application debug logs (`*.log` files, stdout, traceback dumps).

Version 1 exposes no update or delete API for audit rows.

---

## 1. Audited actions

```text
LOGIN_SUCCESS
LOGIN_FAILED
LOGOUT
PASSWORD_CHANGED
ROLE_CHANGED
ACCOUNT_LOCKED
ACCOUNT_UNLOCKED
ALERT_ACKNOWLEDGED
INCIDENT_ASSIGNED
INCIDENT_STATUS_CHANGED
INCIDENT_RESOLVED
RULE_CHANGED
RESPONSE_ACTION_APPROVED
```

Also record (same table, additional `action` values):

```text
USER_CREATED
RESPONSE_ACTION_RECOMMENDED
RESPONSE_ACTION_SIMULATED
LOGOUT_ALL
DETECTOR_UNAVAILABLE
```

Login success/failure already have security events. Audit rows still exist so `AUDITOR` can read a governance trail without SOC event-queue access.

---

## 2. Fields

| Field | Meaning |
| --- | --- |
| `id` | Primary key |
| `actor_id` | User who performed the action; null for system |
| `action` | Enum/code above |
| `resource_type` | `user`, `alert`, `incident`, `rule`, `session`, `system` |
| `resource_id` | String id of the target |
| `old_value` | JSON snapshot (no secrets) |
| `new_value` | JSON snapshot (no secrets) |
| `ip_address` | Actor source IP |
| `timestamp` | Event time |

Never store passwords, token values, or Argon2 hashes in `old_value` / `new_value`. Role changes store role names only.

---

## 3. Access

| Role | Access |
| --- | --- |
| `AUDITOR` | `GET /api/v1/audit` |
| `ADMIN` | `GET /api/v1/audit` |
| `SECURITY_ANALYST` | Incident detail timeline only (subset of rows for that incident) |
| `EMPLOYEE` | Own activity page uses `security_events`, not global audit search |

---

## 4. Retention (prototype)

Version 1 keeps audit rows for the life of the local database. No production WORM store and no blockchain verification (future scope).
