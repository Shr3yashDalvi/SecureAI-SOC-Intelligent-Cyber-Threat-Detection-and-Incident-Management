# Phase 4 Security Events

| Situation | HTTP | Event(s) |
| --- | --- | --- |
| Authorized view PUBLIC/INTERNAL | 200 | `FILE_VIEW` |
| Authorized download PUBLIC/INTERNAL | 200 | `FILE_DOWNLOAD` |
| Authorized view/download CONFIDENTIAL or RESTRICTED | 200 | `FILE_VIEW`/`FILE_DOWNLOAD` + `SENSITIVE_FILE_ACCESS` (`permission_granted=true`) |
| Unauthorized CONFIDENTIAL | 403 | `SENSITIVE_FILE_ACCESS` (`permission_granted=false`) |
| Unauthorized RESTRICTED | 403 | `RESTRICTED_RESOURCE_ACCESS` |
| EMPLOYEE hits `/api/v1/admin/probe` | 403 | `ADMIN_ACCESS_ATTEMPT` |
| ADMIN hits `/api/v1/admin/probe` | 200 | no false `ADMIN_ACCESS_ATTEMPT` |

Events reuse Phase 3 `record_security_event` (`occurred_at`, `received_at`, metadata, correlation fields).

Not generated in Phase 4:

```text
MASS_FILE_DOWNLOAD
risk scores
alerts
incidents
```
