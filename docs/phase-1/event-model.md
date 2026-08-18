# Event Model

An **event** is something that happened. It is not a threat, alert or incident.

Canonical address field: **`source_ip`**. This is the Phase 1 name for Phase 0 `ip_address`.

---

## 1. Common envelope

```json
{
  "event_id": "EVT-1001",
  "user_id": 104,
  "event_type": "LOGIN_FAILED",
  "timestamp": "2026-08-18T22:15:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "DEVICE-01",
  "location": "Pune",
  "resource": "/login",
  "metadata": {}
}
```

### Required fields

| Field | Type | Rules |
| --- | --- | --- |
| `event_id` | string | Unique, pattern `EVT-` + incrementing integer, assigned by the server |
| `event_type` | enum | Must be a Version 1 type listed below |
| `timestamp` | string | ISO-8601 with offset, for example `2026-08-18T22:15:00+05:30` |
| `source_ip` | string | IPv4 or IPv6 as observed by FastAPI |

### Optional / nullable fields

| Field | Rules |
| --- | --- |
| `user_id` | Null only when the user cannot be resolved (unknown email). Prefer the targeted user id on failed login when the email exists. |
| `device_id` | Client device identifier; may be `unknown` |
| `location` | Coarse location label, for example `Pune` or `Unknown` |
| `resource` | Path or file id |
| `metadata` | Object; unknown keys allowed but values must be JSON-serialisable. Do not put passwords or tokens here. |

### ID strategy

- Internal primary key: big integer on `security_events.id`.
- Public `event_id`: `EVT-{n}` allocated by the server. Clients do not choose it except `ADMIN` demo injection, which still must be unique.
- Correlation: enrichment rows set `metadata.parent_event_id` to the raw event’s `event_id`.

### Validation

- Unknown `event_type` → 422.
- Future timestamps beyond a small skew → 422.
- Missing `source_ip` on server-generated events is filled from the request; if still missing → 422.
- `metadata` must not contain `password`, `access_token`, `refresh_token` keys.

---

## 2. Version 1 event types

### Authentication

```text
LOGIN_SUCCESS
LOGIN_FAILED
LOGOUT
```

### Device

```text
DEVICE_SEEN
UNKNOWN_DEVICE_LOGIN
```

### Login context

```text
NORMAL_LOCATION_LOGIN
NEW_LOCATION_LOGIN
OFF_HOURS_LOGIN
```

### Files

```text
FILE_VIEW
FILE_DOWNLOAD
SENSITIVE_FILE_ACCESS
MASS_FILE_DOWNLOAD
```

### Access control

```text
ADMIN_ACCESS_ATTEMPT
RESTRICTED_RESOURCE_ACCESS
```

### Account

```text
ROLE_CHANGED
ACCOUNT_LOCKED
ACCOUNT_UNLOCKED
PASSWORD_CHANGED
```

### Raw vs enrichment

| Kind | Types | When stored |
| --- | --- | --- |
| Raw | `LOGIN_SUCCESS`, `LOGIN_FAILED`, `LOGOUT`, `FILE_VIEW`, `FILE_DOWNLOAD`, `ADMIN_ACCESS_ATTEMPT`, `RESTRICTED_RESOURCE_ACCESS`, `ROLE_CHANGED`, `ACCOUNT_LOCKED`, `ACCOUNT_UNLOCKED`, `PASSWORD_CHANGED`, `DEVICE_SEEN` | Always, when the action occurs |
| Enrichment | `UNKNOWN_DEVICE_LOGIN`, `NORMAL_LOCATION_LOGIN`, `NEW_LOCATION_LOGIN`, `OFF_HOURS_LOGIN`, `SENSITIVE_FILE_ACCESS`, `MASS_FILE_DOWNLOAD` | Additional rows after context evaluation |

Enrichment events are still events, not threats.

---

## 3. Processing pipeline

```text
Event created
    → Validation
    → Normalization
    → Store raw event
    → Feature extraction
    → Security rules
    → Random Forest (if loaded)
    → Isolation Forest (if loaded)
    → Behaviour analysis
    → Risk engine
    → Alert policy
    → Incident policy
    → Notification
    → Audit
```

| Stage | Behaviour |
| --- | --- |
| Event created | Portal or admin injection constructs a candidate event |
| Validation | Schema, types, enum, forbidden metadata keys |
| Normalization | Lowercase emails in metadata if present; trim IPs; UTC stored internally, ISO-8601 with offset on the API |
| Store raw event | Insert `security_events` (and login/file satellite rows when applicable) **before** detection |
| Feature extraction | Sliding-window counters and flags in `ml-contract.md` |
| Security rules | Deterministic rules; write `rule_results` |
| Random Forest | Classification contract; write `ml_predictions` or `UNAVAILABLE` |
| Isolation Forest | Anomaly contract; write `anomaly_results` or `UNAVAILABLE` |
| Behaviour analysis | Compare with `behaviour_profiles` |
| Risk engine | Combine normalized 0–100 scores |
| Alert policy | HIGH → alert; MEDIUM → suspicious flag |
| Incident policy | CRITICAL → alert + incident; optional HIGH escalation |
| Notification | WebSocket to SOC clients |
| Audit | Security-relevant actions listed in `audit-design.md` |

Malformed events stop at validation. They are not stored as SAFE detections.

---

## 4. JSON examples

### LOGIN_FAILED

```json
{
  "event_id": "EVT-1001",
  "user_id": 104,
  "event_type": "LOGIN_FAILED",
  "timestamp": "2026-08-18T02:51:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Unknown",
  "resource": "/api/v1/auth/login",
  "metadata": {
    "reason": "INVALID_CREDENTIALS"
  }
}
```

### LOGIN_SUCCESS

```json
{
  "event_id": "EVT-1020",
  "user_id": 104,
  "event_type": "LOGIN_SUCCESS",
  "timestamp": "2026-08-18T03:00:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/auth/login",
  "metadata": {
    "session_id": "sess-9001"
  }
}
```

### UNKNOWN_DEVICE_LOGIN

```json
{
  "event_id": "EVT-1021",
  "user_id": 104,
  "event_type": "UNKNOWN_DEVICE_LOGIN",
  "timestamp": "2026-08-18T03:00:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/auth/login",
  "metadata": {
    "parent_event_id": "EVT-1020",
    "known_devices": ["OFFICE-LAPTOP-104"]
  }
}
```

### OFF_HOURS_LOGIN

```json
{
  "event_id": "EVT-1022",
  "user_id": 104,
  "event_type": "OFF_HOURS_LOGIN",
  "timestamp": "2026-08-18T03:00:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/auth/login",
  "metadata": {
    "parent_event_id": "EVT-1020",
    "usual_login_start": "09:00",
    "usual_login_end": "18:00"
  }
}
```

### NEW_LOCATION_LOGIN

```json
{
  "event_id": "EVT-1023",
  "user_id": 104,
  "event_type": "NEW_LOCATION_LOGIN",
  "timestamp": "2026-08-18T03:00:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/auth/login",
  "metadata": {
    "parent_event_id": "EVT-1020",
    "usual_locations": ["Pune"]
  }
}
```

### ADMIN_ACCESS_ATTEMPT

```json
{
  "event_id": "EVT-1030",
  "user_id": 104,
  "event_type": "ADMIN_ACCESS_ATTEMPT",
  "timestamp": "2026-08-18T03:02:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/users",
  "metadata": {
    "required_role": "ADMIN",
    "actual_role": "EMPLOYEE"
  }
}
```

### FILE_DOWNLOAD

```json
{
  "event_id": "EVT-1101",
  "user_id": 104,
  "event_type": "FILE_DOWNLOAD",
  "timestamp": "2026-08-18T03:10:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/files/55/download",
  "metadata": {
    "file_id": 55,
    "classification": "CONFIDENTIAL",
    "bytes": 1048576
  }
}
```

### SENSITIVE_FILE_ACCESS

```json
{
  "event_id": "EVT-1102",
  "user_id": 104,
  "event_type": "SENSITIVE_FILE_ACCESS",
  "timestamp": "2026-08-18T03:10:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/files/55/download",
  "metadata": {
    "parent_event_id": "EVT-1101",
    "file_id": 55,
    "classification": "CONFIDENTIAL",
    "permission_granted": false
  }
}
```

### MASS_FILE_DOWNLOAD

```json
{
  "event_id": "EVT-1750",
  "user_id": 104,
  "event_type": "MASS_FILE_DOWNLOAD",
  "timestamp": "2026-08-18T03:25:00+05:30",
  "source_ip": "103.20.10.5",
  "device_id": "UNKNOWN-DEVICE-77",
  "location": "Mumbai",
  "resource": "/api/v1/files",
  "metadata": {
    "downloads_10_min": 150,
    "threshold": 100,
    "window_minutes": 10
  }
}
```

### ROLE_CHANGED

```json
{
  "event_id": "EVT-0800",
  "user_id": 104,
  "event_type": "ROLE_CHANGED",
  "timestamp": "2026-08-18T11:00:00+05:30",
  "source_ip": "10.0.0.8",
  "device_id": "ADMIN-WORKSTATION",
  "location": "Pune",
  "resource": "/api/v1/users/104",
  "metadata": {
    "actor_id": 1,
    "old_role": "EMPLOYEE",
    "new_role": "SECURITY_ANALYST"
  }
}
```

---

## 5. Demo identifiers

```text
Employee: EMP-104
user_id: 104
Normal location: Pune
Normal hours: 09:00–18:00
Known device: OFFICE-LAPTOP-104
Average downloads: 8/day
```
