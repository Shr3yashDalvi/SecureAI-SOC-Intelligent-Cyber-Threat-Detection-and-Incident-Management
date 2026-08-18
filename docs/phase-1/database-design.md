# Database Design

Conceptual PostgreSQL schema for Version 1. **No Alembic migrations or live tables in Phase 1.**

Access is only through FastAPI persistence services. React never connects to PostgreSQL.

Timestamps: `created_at` / `updated_at` timezone-aware. Prefer `timestamptz`.

---

## 1. Authentication

### users

| | |
| --- | --- |
| PK | `id` (bigserial) |
| Fields | `employee_code`, `name`, `email`, `password_hash`, `is_active`, `is_locked`, `locked_until`, `failed_login_count`, `created_at`, `updated_at` |
| Unique | `email`, `employee_code` |
| Indexes | `email`, `employee_code`, `is_locked` |
| Notes | No plaintext password. Role is not the source of truth here. |

### roles

| | |
| --- | --- |
| PK | `id` |
| Fields | `code` (`EMPLOYEE`, `SECURITY_ANALYST`, `ADMIN`, `AUDITOR`), `description` |
| Unique | `code` |

### user_roles

| | |
| --- | --- |
| PK | `id` |
| FKs | `user_id` → users, `role_id` → roles |
| Unique | `user_id` (Version 1: one role per user) |
| Indexes | `role_id` |

### user_sessions

| | |
| --- | --- |
| PK | `id` |
| FKs | `user_id` → users |
| Fields | `refresh_token_hash`, `expires_at`, `revoked_at`, `user_agent`, `source_ip`, `created_at` |
| Unique | `refresh_token_hash` |
| Indexes | `user_id`, `expires_at` |

### user_devices

| | |
| --- | --- |
| PK | `id` |
| FKs | `user_id` → users |
| Fields | `device_id`, `label`, `first_seen_at`, `last_seen_at`, `is_known` |
| Unique | (`user_id`, `device_id`) |
| Indexes | `device_id` |

---

## 2. Portal

### company_files

| | |
| --- | --- |
| PK | `id` |
| Fields | `name`, `storage_path`, `classification` (`PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED`), `byte_size`, `created_by`, `created_at`, `updated_at` |
| FKs | `created_by` → users |
| Indexes | `classification` |

### file_permissions

| | |
| --- | --- |
| PK | `id` |
| FKs | `file_id` → company_files, `user_id` → users nullable, `role_id` → roles nullable |
| Unique | (`file_id`, `user_id`) where user not null; (`file_id`, `role_id`) where role not null |
| Fields | `can_view`, `can_download` |

---

## 3. Security events

### security_events

| | |
| --- | --- |
| PK | `id` |
| Unique | `event_id` (`EVT-n`) |
| FKs | `user_id` → users nullable |
| Fields | `event_type`, `timestamp`, `source_ip`, `device_id`, `location`, `resource`, `metadata` (JSONB), `is_suspicious`, `processing_status`, `created_at` |
| Indexes | (`user_id`, `timestamp`), `event_type`, `source_ip`, `timestamp` |

`processing_status`: `STORED`, `SCORED`, `PARTIAL`, `FAILED`.

### login_history

| | |
| --- | --- |
| PK | `id` |
| FKs | `event_id` → security_events.id, `user_id` → users nullable, `session_id` → user_sessions nullable |
| Fields | `outcome` (`SUCCESS`, `FAILED`), `source_ip`, `device_id`, `location`, `timestamp` |
| Indexes | (`user_id`, `timestamp`), `source_ip` |

### file_access_events

| | |
| --- | --- |
| PK | `id` |
| FKs | `event_id` → security_events.id, `user_id` → users, `file_id` → company_files |
| Fields | `access_type` (`VIEW`, `DOWNLOAD`), `classification`, `bytes`, `timestamp` |
| Indexes | (`user_id`, `timestamp`), `file_id` |

---

## 4. Detection

### detection_rules

| | |
| --- | --- |
| PK | `id` |
| Unique | `rule_code` (`RULE-AUTH-001`, …) |
| Fields | `name`, `enabled`, `threshold_json`, `window_minutes`, `contribution_score`, `severity`, `threat_type`, `updated_at`, `updated_by` |

### rule_results

| | |
| --- | --- |
| PK | `id` |
| FKs | `event_id` → security_events, `rule_id` → detection_rules |
| Fields | `matched`, `contribution_score`, `explanation`, `created_at` |
| Indexes | `event_id`, `rule_id` |

### ml_predictions

| | |
| --- | --- |
| PK | `id` |
| FKs | `event_id` → security_events, `model_version_id` → model_versions nullable |
| Fields | `prediction`, `attack_probability`, `ml_score`, `status`, `created_at` |
| Unique | `event_id` |

`attack_probability` is optional class probability, never labelled as accuracy.

### anomaly_results

| | |
| --- | --- |
| PK | `id` |
| FKs | `event_id` → security_events, `model_version_id` → model_versions nullable |
| Fields | `is_anomaly`, `raw_anomaly_score`, `normalized_anomaly_risk`, `status`, `created_at` |
| Unique | `event_id` |

### behaviour_profiles

| | |
| --- | --- |
| PK | `id` |
| FKs | `user_id` → users unique |
| Fields | `usual_login_start`, `usual_login_end`, `usual_locations` (JSONB), `average_daily_downloads`, `average_downloads_per_hour`, `common_resources` (JSONB), `average_request_rate`, `updated_at` |

Known devices live in `user_devices`.

### risk_assessments

| | |
| --- | --- |
| PK | `id` |
| FKs | `event_id` → security_events unique |
| Fields | `ml_score`, `anomaly_score`, `rule_score`, `behaviour_score`, `final_risk`, `display_score`, `risk_level`, `completeness`, `weight_profile` (JSONB), `created_at` |
| Indexes | `risk_level`, `display_score` |

---

## 5. SOC

### alerts

| | |
| --- | --- |
| PK | `id` |
| Unique | `alert_code` |
| FKs | `event_id` → security_events, `user_id` → users nullable, `risk_assessment_id` → risk_assessments |
| Fields | `threat_type`, `risk_score`, `severity`, `status`, `created_at`, `acknowledged_by`, `acknowledged_at` |
| Indexes | `status`, `severity`, `created_at`, `user_id` |

Optional `alert_events` (alert_id, event_id) for deduped related events.

### incidents

| | |
| --- | --- |
| PK | `id` |
| Unique | `incident_code` |
| FKs | `alert_id` → alerts, `assigned_to` → users nullable |
| Fields | `title`, `description`, `threat_type`, `severity`, `risk_score`, `status`, `created_at`, `updated_at`, `resolved_at` |
| Indexes | `status`, `assigned_to`, `severity`, `created_at` |

### incident_notes

| | |
| --- | --- |
| PK | `id` |
| FKs | `incident_id` → incidents, `author_id` → users |
| Fields | `body`, `created_at` |

### incident_actions

| | |
| --- | --- |
| PK | `id` |
| FKs | `incident_id` → incidents, `recommended_by` → users, `approved_by` → users nullable |
| Fields | `action_type`, `status`, `details` (JSONB), `created_at`, `executed_at` |

### notifications

| | |
| --- | --- |
| PK | `id` |
| FKs | `alert_id` nullable, `incident_id` nullable, `user_id` nullable (recipient) |
| Fields | `type`, `payload` (JSONB), `read_at`, `created_at` |

---

## 6. Monitoring

### audit_logs

| | |
| --- | --- |
| PK | `id` |
| FKs | `actor_id` → users nullable |
| Fields | `action`, `resource_type`, `resource_id`, `old_value` (JSONB), `new_value` (JSONB), `ip_address`, `timestamp` |
| Indexes | (`actor_id`, `timestamp`), `action`, `timestamp` |

### model_versions

| | |
| --- | --- |
| PK | `id` |
| Unique | `name` (`rf-v1`, `if-v1`) |
| Fields | `model_type`, `artifact_path`, `created_at`, `is_active` |

### model_metrics

| | |
| --- | --- |
| PK | `id` |
| FKs | `model_version_id` → model_versions |
| Fields | `metric_name`, `metric_value`, `split`, `recorded_at` |
| Notes | Insert only after real evaluation. No invented accuracy. |

### analyst_feedback

| | |
| --- | --- |
| PK | `id` |
| FKs | `incident_id` → incidents, `analyst_id` → users |
| Fields | `label` (`TRUE_POSITIVE`, `FALSE_POSITIVE`, `UNSURE`), `comment`, `created_at` |

---

## 7. ER diagram

```mermaid
erDiagram
  USER ||--o{ USER_DEVICE : has
  USER ||--o{ USER_SESSION : opens
  USER ||--o{ USER_ROLE : has
  ROLE ||--o{ USER_ROLE : grants
  USER ||--o{ SECURITY_EVENT : generates
  USER ||--o{ BEHAVIOUR_PROFILE : has
  SECURITY_EVENT ||--o| LOGIN_HISTORY : details
  SECURITY_EVENT ||--o| FILE_ACCESS_EVENT : details
  SECURITY_EVENT ||--o{ RULE_RESULT : evaluated
  DETECTION_RULE ||--o{ RULE_RESULT : fires
  SECURITY_EVENT ||--o| ML_PREDICTION : scored
  SECURITY_EVENT ||--o| ANOMALY_RESULT : scored
  SECURITY_EVENT ||--o| RISK_ASSESSMENT : produces
  MODEL_VERSION ||--o{ ML_PREDICTION : versions
  MODEL_VERSION ||--o{ ANOMALY_RESULT : versions
  RISK_ASSESSMENT ||--o{ ALERT : may_create
  ALERT ||--o| INCIDENT : may_open
  INCIDENT ||--o{ INCIDENT_NOTE : has
  INCIDENT ||--o{ INCIDENT_ACTION : has
  COMPANY_FILE ||--o{ FILE_PERMISSION : controls
  USER ||--o{ AUDIT_LOG : actor
```

---

## 8. Explicitly not created in Phase 1

SQL DDL, Alembic revisions, seed SQL, production indexes beyond this plan.
