# Phase 11 Testing

## Default suite (SQLite stand-in)

```powershell
cd backend
.\.venv\Scripts\pytest.exe
```

Does not require live PostgreSQL.

## Live PostgreSQL tests

Marked `postgres`. They skip when the configured database is unreachable:

```powershell
cd backend
.\.venv\Scripts\pytest.exe -m postgres
```

## Frontend

```powershell
cd frontend
npm test
npm run build
```

## Setup artifacts (not product failures)

- Port 5432 password authentication failure on the Windows PostgreSQL service
  led to the 5433 user-space cluster. Documented, not a current API defect.
- One hung `alembic current` targeted the stale localhost connection and was
  stopped before final validation.
- Port 8000 was briefly occupied by a leftover Phase 10 SQLite QA process. That
  process was replaced with the PostgreSQL-backed FastAPI instance before live
  testing.

## Live checks performed

- psql `SELECT 1`
- SQLAlchemy `SELECT 1`
- Alembic upgrade on empty `secureai_soc_migrate` and on `secureai_soc`
- Idempotent seed
- Authentication, RBAC, files, dashboard
- EMP-104 ATO + low-and-slow
- ML missing-artifact fallback
- Secret scan of the repository (placeholders only in examples)
