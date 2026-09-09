# Phase 4 Demo Flow

```text
EMP-104 login
→ Employee portal
→ View employee-policy.pdf → FILE_VIEW
→ Download employee-policy.pdf → FILE_DOWNLOAD
→ Attempt admin-user-export.csv → 403 → RESTRICTED_RESOURCE_ACCESS
→ Attempt /api/v1/admin/probe → 403 → ADMIN_ACCESS_ATTEMPT
```

Still pending for later phases:

```text
18 failed logins correlation
03:00 simulated injector
650 confidential downloads / MASS_DOWNLOAD
Random Forest / Isolation Forest / SHAP
Risk / Alerts / Incidents
```
