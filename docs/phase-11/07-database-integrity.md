# Database Integrity

Compared SQLAlchemy models with the live `secureai_soc` schema after Alembic head.

```text
Tables: 23 including alembic_version
Primary keys: present on application tables
Foreign keys: 34
Unique constraints: 17
Indexes: 56
Schema drift: none observed for expected entities
```

JSONB columns, timezone-aware timestamps (`occurred_at` / `received_at`), and cascade FKs from the migration chain are in use. The application role `secureai` is not a superuser.

Seed is idempotent: a second `python -m app.scripts.seed_demo` does not duplicate roles, users, or files.
