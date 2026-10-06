# Live Migration Validation

Alembic history is a single linear chain:

```text
<base>
  → 20260904_0001 create_initial_schema
  → 20260909_0002 research_alignment_schema
  → 20260909_0003 add_company_file_description
  → 20260909_0004 detection_pipeline_schema
  → 20261005_0005 add_alert_incident_workflow
  → 20261006_0006 add_full_ml_risk_fields (head)
```

## Fresh database

`secureai_soc_migrate` was created empty and upgraded with `alembic upgrade head`. All six revisions applied in order.

## Application database

`secureai_soc` was also empty and upgraded with the same command to head `20261006_0006`.

```text
alembic heads     → 20261006_0006 (single head)
alembic current   → 20261006_0006 (head)
Live apply        → VERIFIED
```

Offline SQL compile was not used as the verification method.

An earlier `alembic current` hung while still pointing at `localhost` (IPv6 / port
5432 path). That process was terminated. Final validation uses
`DATABASE_HOST=127.0.0.1` and port **5433**.
