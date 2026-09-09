# Phase 2 Checklist

## Design

- [x] Phase 1 documentation reviewed

## Backend

- [x] Python backend initialized
- [x] FastAPI application starts
- [x] API versioning configured (`/api/v1`)
- [x] Central configuration implemented
- [x] `.env.example` created
- [x] real `.env` ignored
- [x] SQLAlchemy configured
- [x] database sessions configured
- [x] declarative base configured
- [x] initial ORM models created
- [x] relationships defined
- [x] indexes/constraints reviewed
- [x] Alembic configured
- [x] initial migration generated (`create_initial_schema`)
- [x] research alignment migration generated (`research_alignment_schema`)
- [ ] migration successfully applied (local step: create role/DB then `alembic upgrade head`)
- [x] `/health` works
- [x] `/health/database` endpoint implemented (returns 503 until DB is migrated)
- [x] `DEMO_MODE` config (default false)
- [x] backend tests pass

## Frontend

- [x] React + TypeScript initialized
- [x] Material UI installed
- [x] React Router foundation created
- [x] central Axios client created
- [x] frontend health/status page created
- [x] basic frontend test passes

## Docker / integration

- [x] Docker Compose configured
- [x] PostgreSQL volume configured
- [x] FastAPI container configured
- [x] React container configured
- [ ] Docker Compose runtime validated (Docker not installed in current environment)
- [ ] React → FastAPI live check (run after backend + DB are up)
- [ ] FastAPI → PostgreSQL live check (run after migration)

## Research alignment

- [x] Phase 1 vs research conflicts documented
- [x] EMP-104 / behaviour / event / risk-floor / confidential metadata supported in schema
- [x] `docs/demo/account-takeover-scenario.md` written
- [x] `docs/demo/low-and-slow-exfiltration.md` written (research-only)
- [x] Attack/detection pipeline **not** implemented (schema/docs only)

## Docs / hygiene

- [x] Phase 2 docs created
- [x] README updated
- [x] PROJECT_STATUS updated
- [x] No JWT implementation yet
- [x] No full auth implementation yet
- [x] No security rules yet
- [x] No ML implementation yet
- [x] No risk engine yet
- [x] No alerts/incidents logic yet
- [x] Secrets excluded from commits
- [x] Git identity verified
- [x] No Cursor/AI attribution added in source/docs
