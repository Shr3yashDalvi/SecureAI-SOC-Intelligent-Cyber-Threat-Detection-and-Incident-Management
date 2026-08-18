# Alert Design

An **alert** is a notification created when combined risk reaches HIGH or CRITICAL. It is not the raw event and not the incident case.

---

## 1. Policy

```text
SAFE     → store event
LOW      → store event
MEDIUM   → store event, mark suspicious
HIGH     → create alert
CRITICAL → create alert + incident
```

A `SECURITY_ANALYST` or `ADMIN` may escalate a HIGH alert to an incident. CRITICAL already creates both.

Do not open an alert for SAFE/LOW. Do not invent a second parallel alert stream in the browser.

---

## 2. Fields

| Field | Meaning |
| --- | --- |
| `id` | Internal primary key |
| `alert_code` | Public id, for example `ALT-2001` |
| `event_id` | Triggering `security_events.event_id` (primary event) |
| `user_id` | Subject user when known |
| `threat_type` | One of the six Version 1 threat codes, or `MULTIPLE` if several rules fired |
| `risk_assessment_id` | FK to `risk_assessments` |
| `risk_score` | Display score 0–100 |
| `severity` | `HIGH` or `CRITICAL` for alert rows (MEDIUM is suspicious, not an alert) |
| `status` | See below |
| `created_at` | Timestamp |
| `acknowledged_by` | User id or null |
| `acknowledged_at` | Timestamp or null |

Related events are queried by `user_id` and time window, not duplicated on the alert row.

---

## 3. Statuses

```text
NEW
ACKNOWLEDGED
ESCALATED
CLOSED
```

| From | To | Who | Meaning |
| --- | --- | --- | --- |
| NEW | ACKNOWLEDGED | Analyst, Admin | Seen, work starting |
| NEW or ACKNOWLEDGED | ESCALATED | Analyst, Admin, or system | Incident exists / created |
| ACKNOWLEDGED or ESCALATED | CLOSED | Analyst, Admin | No further alert-queue work (incident may still be open) |
| NEW | ESCALATED | System | Auto when CRITICAL creates an incident |

Invalid: `CLOSED` → `NEW`; `ESCALATED` → `NEW`.

---

## 4. Deduping (Version 1)

If the same `user_id` + `threat_type` already has a `NEW` or `ACKNOWLEDGED` alert in the last 30 minutes, attach the new event to that alert (link table `alert_events`) instead of opening a duplicate queue item. CRITICAL still opens an incident if none is open for that alert.

---

## 5. Notifications

When an alert is created, FastAPI emits a WebSocket message to authorised SOC clients:

```json
{
  "type": "ALERT_CREATED",
  "alert_code": "ALT-2001",
  "severity": "CRITICAL",
  "user_id": 104,
  "risk_score": 92
}
```

WebSockets notify; investigation still uses REST.

---

## 6. RBAC

| Action | Roles |
| --- | --- |
| List/get | `SECURITY_ANALYST`, `ADMIN` |
| Acknowledge / close / escalate | `SECURITY_ANALYST`, `ADMIN` |
| Employee / auditor global alert queue | No |
