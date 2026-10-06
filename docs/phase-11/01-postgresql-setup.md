# Phase 11 PostgreSQL Setup

Phase 11 uses **native PostgreSQL 16**. Docker is not installed and is not required.

## What was used

The Windows PostgreSQL 16 service on port **5432** rejected the local `secureai`
application password (`password authentication failed`). `pg_hba.conf` was not
changed. Phase 11 therefore used an **isolated native user-space PostgreSQL 16
cluster on port 5433**, created with the already-installed binaries
(`scripts/ensure_native_postgres.py`).

That 5433 cluster successfully supported:

```text
psql
SQLAlchemy
Alembic (live apply to 20261006_0006)
FastAPI
end-to-end integration tests
```

Connect with `DATABASE_HOST=127.0.0.1` (not `localhost`) so the client does not
try IPv6 first. An earlier `alembic current` invocation hung because it targeted
the stale `localhost`/5432 path; that process was stopped and is **not** a
migration failure.

## Application database

```text
Host: 127.0.0.1
Port: 5433
Database: secureai_soc
Role: secureai (LOGIN, not a superuser)
listen_addresses: 127.0.0.1
```

Credentials belong only in `backend/.env`. Never commit the real password.

## Environment

Copy `backend/.env.example` to `backend/.env` and set:

```text
DATABASE_HOST
DATABASE_PORT
DATABASE_NAME
DATABASE_USER
DATABASE_PASSWORD
JWT_SECRET   (at least 32 characters, unique locally)
DEMO_MODE=true   (only when seeding research users)
```

`DATABASE_URL` is optional. If empty, the URI is built from the `DATABASE_*` fields. Special characters in the password are URL-encoded.

## Commands

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python ..\scripts\ensure_native_postgres.py
alembic upgrade head
$env:DEMO_MODE = "true"
python -m app.scripts.seed_demo
uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd frontend
copy .env.example .env
npm run dev
```

## Historical 5432 authentication failure

The Windows PostgreSQL 16 service on port 5432 rejected the `secureai` password stored in `backend/.env` (`password authentication failed for user "secureai"`). `pg_hba.conf` was left unchanged (`scram-sha-256`). Phase 11 verified against a native user-space PostgreSQL 16 cluster on port 5433 using the already-installed binaries. The application role is not a superuser.

## Seed passwords

Demo passwords are read from environment variables / local `.env`:

```text
DEMO_EMP104_PASSWORD
DEMO_ADMIN_PASSWORD
DEMO_ANALYST_PASSWORD
DEMO_AUDITOR_PASSWORD
```

They must not be committed.
