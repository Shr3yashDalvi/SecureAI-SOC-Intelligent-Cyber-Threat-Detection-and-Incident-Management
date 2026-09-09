# Phase 1 vs Research Alignment Conflicts

Recorded during the Phase 2 research-alignment pass.

| Topic | Phase 1 | Research prompt | Chosen interpretation |
| --- | --- | --- | --- |
| Event time | `timestamp` | `occurred_at` + `received_at` | DB column renamed to `occurred_at`; Phase 1 API field `timestamp` maps to `occurred_at`. Add `received_at` for ingest time. |
| Device field | `device_id` | `device_identifier` | Keep `device_id` (Phase 1). Research text uses the same value (example `OFFICE-LAPTOP-104`). |
| Location | single `location` | `city` + `country` | Keep `location` for coarse label (`Pune`); add nullable `city` / `country`. |
| Trusted device | `is_known` + `label` | `is_trusted` + `device_name` | Keep Phase 1 names. `is_known` means trusted/known device; `label` stores the display name. |
| File class | `classification` | `sensitivity` | Keep `classification` with the same enum values `PUBLIC` / `INTERNAL` / `CONFIDENTIAL` / `RESTRICTED`. |
| Behaviour place | `usual_locations` JSONB | `usual_city` / `usual_country` | Keep JSONB list; add `usual_city` / `usual_country` for EMP-104 (`Pune`). |
| Risk extras | `display_score`, `completeness`, `weight_profile` | `base_risk`, risk-floor fields | Keep Phase 1 fields; **add** `base_risk`, `risk_floor_applied`, `risk_floor_reason`. |
| Missing tables | listed in Phase 1 | required here | Add `rule_results`, `ml_predictions`, `anomaly_results`, `analyst_feedback`. |

No Version 1 threat/event type names were changed.
