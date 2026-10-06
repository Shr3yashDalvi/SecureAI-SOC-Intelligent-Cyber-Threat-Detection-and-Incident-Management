# Phase 10 Testing

Frontend tests cover role landing, light/dark mapping, dashboard cards, empty
and error states, alert/incident pages, ML model status, auditor read-only
console, and employee SOC denial.

Backend tests cover `GET /api/v1/dashboard/overview`:

- 401 unauthenticated
- 403 employee
- 200 analyst, admin, auditor
- aggregation counts for a seeded CRITICAL case

Phase 9 ML tests remain in the suite.
