# Phase 5 — Event Processing

Security analysis uses `occurred_at` (timezone-aware), not `created_at`.

## Pipeline

```text
Security Events → Correlation windows → Feature snapshot
```

## Core features

`failed_logins_5_min`, `failed_logins_30_min`, `login_hour`, `is_off_hours`,
`is_known_device`, `is_new_location`, `downloads_10_min`, `sensitive_downloads_10_min`,
`admin_access_attempt`, `restricted_access_attempt`, `requests_5_min`,
`bytes_transferred`, `downloads_8h`, `sensitive_downloads_8h`

## Correlation note

Auth features are taken from the latest `LOGIN_SUCCESS` within 60 minutes before the
reference event (when present), while download/admin features use the reference
`occurred_at`. This keeps EMP-104 account-takeover sequences coherent.

## Storage

`event_feature_snapshots` — unique on `reference_event_id` (idempotent).

## requests_5_min categories

`LOGIN_SUCCESS`, `LOGIN_FAILED`, `FILE_DOWNLOAD`, `SENSITIVE_FILE_ACCESS`,
`ADMIN_ACCESS_ATTEMPT`, `RESTRICTED_RESOURCE_ACCESS`
