# Project Status

Current Phase: Phase 7 — Behaviour Scoring + PRE-ML Risk Engine  
Status: COMPLETE / TEST VALIDATED (Phases 5–7)

## Phase 5–7 summary

Event correlation, feature engineering, deterministic rules, behaviour scoring, and
PRE-ML risk (with floors) are implemented and covered by automated tests.

```text
Database integration: PENDING VERIFICATION
Live PostgreSQL: PENDING
Alembic 0004 Live Apply: PENDING VERIFICATION
```

Reason: local `secureai` PostgreSQL password authentication still fails.
Detection pipeline tests validate against the project's SQLite test configuration,
not a live PostgreSQL apply of migration 0004.

### Implemented (Phases 5–7)

- security event correlation windows (`occurred_at`)
- research-aligned feature snapshots (`event_feature_snapshots`)
- deterministic rule engine (six frozen threats)
- behaviour deviation scoring
- PRE-ML risk formula (rules + behaviour only)
- risk floors and SAFE…CRITICAL bands
- idempotent pipeline processing
- optional security read/process API (ADMIN / SECURITY_ANALYST)

### Explicitly not implemented yet

- Random Forest
- Isolation Forest
- SHAP
- full research risk formula (35% ML / 25% anomaly / 25% rules / 15% behaviour)
- Alerts
- Incidents
- complete SOC dashboard

## Phase 2–4

Foundation, authentication, and demo portal remain in place. Live PostgreSQL
verification is still pending on this machine (`secureai` auth failure).

## Next Phase

Phase 8 — Alerts and Incidents (after PRE-ML risk)

Update this file at the end of each future phase.
