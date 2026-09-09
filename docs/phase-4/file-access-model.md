# File Access Model

Sensitivity labels (unchanged):

```text
PUBLIC
INTERNAL
CONFIDENTIAL
RESTRICTED
```

## Default role policy

| Sensitivity | EMPLOYEE | SECURITY_ANALYST | ADMIN | AUDITOR |
| --- | --- | --- | --- | --- |
| PUBLIC | view+download | view+download | view+download | view only (list limited) |
| INTERNAL | view+download | view+download | view+download | denied |
| CONFIDENTIAL | denied unless explicit permission | denied unless explicit | allowed | denied |
| RESTRICTED | denied unless explicit permission | denied unless explicit | allowed | denied |

EMP-104 is seeded with **no** automatic CONFIDENTIAL/RESTRICTED grants.

## Enforcement

All checks run in FastAPI (`app/files/service.py`). Frontend labels (`Allowed` / `Restricted`) are UX only.

Storage paths are resolved under `backend/demo_storage/` only. Path traversal is rejected.
