# Phase 8 — Incident Workflow

Incidents are cases for CRITICAL risk (automatic) or escalated HIGH alerts (analyst/admin).

## Statuses

```text
NEW
ASSIGNED
UNDER_INVESTIGATION
CONFIRMED_THREAT
FALSE_POSITIVE
CONTAINED
RESOLVED
CLOSED
```

## Valid transitions

| From | Allowed next |
| --- | --- |
| NEW | ASSIGNED, UNDER_INVESTIGATION |
| ASSIGNED | UNDER_INVESTIGATION |
| UNDER_INVESTIGATION | CONFIRMED_THREAT, FALSE_POSITIVE |
| CONFIRMED_THREAT | CONTAINED |
| CONTAINED | RESOLVED |
| FALSE_POSITIVE | CLOSED |
| RESOLVED | CLOSED |
| CLOSED | none |

Illegal transitions return `409 INVALID_TRANSITION`.

## Idempotency

`incidents.alert_id` is unique. Reprocessing the same CRITICAL alert reuses the same incident.
