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

Files:

```text
backend/alembic/versions/20260904_0001_create_initial_schema.py
backend/alembic/versions/20260909_0002_research_alignment_schema.py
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

- `security_events` (`occurred_at`, `received_at`, `city`, `country`, indexes on `user_id` / `event_type` / `occurred_at` / `source_ip`)
- `detection_rules`, `rule_results`
- `ml_predictions`, `anomaly_results`
- `behaviour_profiles` (includes `usual_city` / `usual_country` for EMP-104 baselines)
- `risk_assessments` (includes `base_risk`, `risk_floor_applied`, `risk_floor_reason`)
- `model_versions`, `analyst_feedback`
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
