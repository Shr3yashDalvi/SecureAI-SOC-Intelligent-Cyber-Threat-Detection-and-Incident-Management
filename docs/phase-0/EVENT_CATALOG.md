# Event Catalogue

**Phase:** 0 — conceptual freeze only. This schema is **not** implemented as code or SQL in Phase 0.

An **event** is something that happened. It is not a threat, alert or incident.

---

## 1. Common event schema (conceptual)

```json
{
  "event_id": "EVT-1001",
  "user_id": 104,
  "event_type": "LOGIN_FAILED",
  "timestamp": "ISO-8601 timestamp",
  "ip_address": "IP address",
  "device_id": "device identifier",
  "location": "location/country",
  "resource": "/login",
  "metadata": {}
}
```

Field intent:

| Field | Intent |
| --- | --- |
| `event_id` | Stable unique identifier for the event record |
| `user_id` | Subject user when known (failed logins may still bind to a username/user id when available) |
| `event_type` | One of the frozen Version 1 types below |
| `timestamp` | Occurrence time in ISO-8601 |
| `ip_address` | Source IP as observed by the application |
| `device_id` | Client/device identifier used for device reputation |
| `location` | Coarse location/country used for “new location” logic |
| `resource` | Path or resource name involved |
| `metadata` | Event-specific details (file class, attempt count context, previous role, etc.) |

Exact physical column types are a Phase 1 design task.

---

## 2. Version 1 raw events (frozen minimum)

### Authentication session

| Event type | Typical meaning |
| --- | --- |
| `LOGIN_SUCCESS` | Successful authentication |
| `LOGIN_FAILED` | Failed authentication |
| `LOGOUT` | Session ended by user or system logout |

### Device

| Event type | Typical meaning |
| --- | --- |
| `DEVICE_SEEN` | A known or newly recorded device was observed |
| `UNKNOWN_DEVICE_LOGIN` | Successful or attempted login from a device not on the user’s known list |

### Location and time

| Event type | Typical meaning |
| --- | --- |
| `NORMAL_LOCATION_LOGIN` | Login from a usual location for that user |
| `NEW_LOCATION_LOGIN` | Login from a new or unusual location |
| `OFF_HOURS_LOGIN` | Login outside the user’s normal hours baseline |

### Files

| Event type | Typical meaning |
| --- | --- |
| `FILE_VIEW` | Permitted or attempted file view |
| `FILE_DOWNLOAD` | File download |
| `SENSITIVE_FILE_ACCESS` | Access involving `CONFIDENTIAL` or `RESTRICTED` files |
| `MASS_FILE_DOWNLOAD` | Download volume that meets a mass-download rule/threshold |

### Access control

| Event type | Typical meaning |
| --- | --- |
| `ADMIN_ACCESS_ATTEMPT` | Attempt to use an administrator-only resource |
| `RESTRICTED_RESOURCE_ACCESS` | Access or attempt against a restricted resource |

### Account administration

| Event type | Typical meaning |
| --- | --- |
| `ROLE_CHANGED` | A user’s role assignment changed |
| `ACCOUNT_LOCKED` | Account locked |
| `ACCOUNT_UNLOCKED` | Account unlocked |
| `PASSWORD_CHANGED` | Password changed |

Version 1 does not add network, packet, or unrelated SaaS events to this live catalogue.

---

## 3. Event vs derived detections

Some rows above are **raw portal actions** (`LOGIN_FAILED`, `FILE_DOWNLOAD`).  
Others may be **enrichment events** emitted when the pipeline labels context (`UNKNOWN_DEVICE_LOGIN`, `OFF_HOURS_LOGIN`, `MASS_FILE_DOWNLOAD`).

Phase 1 will decide whether enrichments are:

- stored as additional `event_type` rows, or
- stored once as the raw event plus metadata flags.

Either approach must remain queryable by the SOC. Do not treat enrichment events as “threats” by themselves; threats are inferred patterns (see `THREAT_CATALOG.md`).

---

## 4. File classification values (portal)

Demo files are classified as:

- `PUBLIC`
- `INTERNAL`
- `CONFIDENTIAL`
- `RESTRICTED`

These classifications are attributes of files, not event types. They appear in event `metadata` or `resource` context when files are viewed or downloaded.

---

## 5. Future-scope events

Network, API-security, extra identity, and database events are **not** Version 1 raw events. See `FUTURE_SCOPE.md`.
