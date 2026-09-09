# Database Setup (Phase 2)

## Engine

PostgreSQL 16 with SQLAlchemy 2 and Alembic.

Connection is built from:

```text
DATABASE_HOST
DATABASE_PORT
DATABASE_NAME
DATABASE_USER
DATABASE_PASSWORD
```

or an optional full `DATABASE_URL`.

Driver: `postgresql+psycopg` (psycopg v3).

## Migration

File:

```text
backend/alembic/versions/20260904_0001_create_initial_schema.py
```

Apply:

```powershell
cd backend
alembic upgrade head
```

## Tables created

Authentication / portal:

- `users`, `roles`, `user_roles`
- `user_sessions`, `user_devices`
- `company_files`, `file_permissions`

Security / detection / SOC storage:

- `security_events`
- `detection_rules`, `behaviour_profiles`, `risk_assessments`
- `model_versions`
- `alerts`, `incidents`, `incident_notes`, `incident_actions`
- `audit_logs`

## Seed

Role codes only:

```text
EMPLOYEE
SECURITY_ANALYST
ADMIN
AUDITOR
```

No admin password seed in Phase 2.

## Development reset

```sql
DROP DATABASE secureai_soc;
CREATE DATABASE secureai_soc OWNER secureai;
```

Then re-run `alembic upgrade head`.

Do not use this reset procedure against shared or production data.
