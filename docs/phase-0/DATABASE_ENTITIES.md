# Database Entities (Conceptual)

**Phase:** 0 — proposed entities only.  
**Do not create SQL tables or Alembic migrations in Phase 0.**

Database: **PostgreSQL**. Access only through the FastAPI persistence layer.

---

## 1. Proposed entity groups

### Authentication

```text
users
roles
user_roles
user_sessions
user_devices
```

### Company portal

```text
company_files
file_permissions
```

### Security event domain

```text
security_events
login_history
file_access_events
```

### Detection

```text
detection_rules
rule_results
ml_predictions
anomaly_results
behaviour_profiles
risk_assessments
```

### SOC operations

```text
alerts
incidents
incident_notes
incident_actions
notifications
```

### Governance / monitoring

```text
audit_logs
model_versions
model_metrics
analyst_feedback
```

---

## 2. Conceptual relationships

```mermaid
erDiagram
  USERS ||--o{ USER_ROLES : has
  ROLES ||--o{ USER_ROLES : grants
  USERS ||--o{ USER_SESSIONS : opens
  USERS ||--o{ USER_DEVICES : uses
  USERS ||--o{ SECURITY_EVENTS : generates
  USERS ||--o{ BEHAVIOUR_PROFILES : has
  COMPANY_FILES ||--o{ FILE_PERMISSIONS : controls
  USERS ||--o{ FILE_PERMISSIONS : allowed
  SECURITY_EVENTS ||--o| LOGIN_HISTORY : may_detail
  SECURITY_EVENTS ||--o| FILE_ACCESS_EVENTS : may_detail
  SECURITY_EVENTS ||--o{ RULE_RESULTS : evaluated_by
  SECURITY_EVENTS ||--o{ ML_PREDICTIONS : scored_by
  SECURITY_EVENTS ||--o{ ANOMALY_RESULTS : scored_by
  SECURITY_EVENTS ||--o{ RISK_ASSESSMENTS : produces
  DETECTION_RULES ||--o{ RULE_RESULTS : fires
  MODEL_VERSIONS ||--o{ ML_PREDICTIONS : produced_with
  MODEL_VERSIONS ||--o{ MODEL_METRICS : tracked_in
  RISK_ASSESSMENTS ||--o{ ALERTS : may_create
  ALERTS ||--o| INCIDENTS : may_open
  INCIDENTS ||--o{ INCIDENT_NOTES : has
  INCIDENTS ||--o{ INCIDENT_ACTIONS : recommends
  USERS ||--o{ AUDIT_LOGS : actor
  INCIDENTS ||--o{ ANALYST_FEEDBACK : receives
  NOTIFICATIONS }o--|| ALERTS : may_reference
  NOTIFICATIONS }o--|| INCIDENTS : may_reference
```

---

## 3. Relationship notes

- `users` are demo-organisation principals. Roles are associated through `user_roles`.
- `user_devices` supports known vs unknown device logic.
- `company_files` hold classification (`PUBLIC` / `INTERNAL` / `CONFIDENTIAL` / `RESTRICTED`).
- `security_events` is the canonical event store matching the conceptual schema in `EVENT_CATALOG.md`.
- `login_history` and `file_access_events` may be specialised tables **or** projections of `security_events`. Phase 1 chooses the physical model; both names stay in the conceptual model so the domain is not lost.
- Each event may have rule results, an ML prediction, an anomaly result and a risk assessment.
- Isolation Forest outputs are stored as anomaly results; the **normalized 0–100** anomaly risk belongs with risk/anomaly records, not as a fake “attack probability” column name.
- `alerts` and `incidents` follow `INCIDENT_WORKFLOW.md`. Not every event creates either row.
- `incident_actions` records recommended, approved, simulated or executed responses.
- `model_versions` / `model_metrics` exist so later evaluation numbers can be stored honestly. Phase 0 stores **no invented metrics**.
- `analyst_feedback` supports later weight/threshold tuning (false positive / miss feedback).

---

## 4. Explicitly not created now

- SQL DDL
- Alembic revisions
- Indexes, constraints, enums in the database
- Seed data
