# Phase 8 — Alert Engine

Alerts are created from persisted PRE-ML (or later FULL) risk assessments. They are not raw events.

## Policy (Phase 1)

```text
SAFE     → store risk only
LOW      → store risk only
MEDIUM   → mark event suspicious; no automatic alert
HIGH     → create alert
CRITICAL → create alert + incident
```

## Statuses (Phase 1)

```text
NEW
ACKNOWLEDGED
ESCALATED
CLOSED
```

CRITICAL auto-creation sets the alert to `ESCALATED` because an incident exists.

## Idempotency

One `risk_assessment_id` maps to at most one alert (`uq_alerts_risk_assessment_id`).

## Primary threat

Triggered rule results pick a principal threat, preferring `POSSIBLE_ACCOUNT_TAKEOVER` when it fired. Supporting threats remain on the detail payload.

## Deferred / not implemented

```text
WebSockets: DEFERRED
Random Forest: NOT IMPLEMENTED
Isolation Forest: NOT IMPLEMENTED
SHAP: NOT IMPLEMENTED
Full Research Risk: NOT IMPLEMENTED
Full SOC Dashboard: NOT IMPLEMENTED
```
