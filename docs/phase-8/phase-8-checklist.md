# Phase 8 Checklist

- [x] Alert policy HIGH / CRITICAL
- [x] Alert idempotency on risk_assessment_id
- [x] CRITICAL → incident; HIGH → alert only
- [x] Incident state machine (Phase 1 transitions)
- [x] Notes, assignment, recommended actions
- [x] Audit trail for analyst actions
- [x] RBAC (employee 403; auditor read-only)
- [x] Functional `/soc/alerts` and `/soc/incidents` pages
- [x] PRE_ML display; NULL ML / anomaly shown as pending
- [x] EMP-104 ATO produces one alert and one incident
- [ ] Live PostgreSQL / Alembic 0005 apply (PENDING VERIFICATION)
- [ ] WebSockets (deferred)
- [ ] Final SOC dashboard (later)
