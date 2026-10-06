# Role-Based Themes

| Role | Theme | Layout |
| --- | --- | --- |
| EMPLOYEE | Light corporate | `EmployeeLayout` |
| SECURITY_ANALYST | Dark SOC | `SocLayout` |
| ADMIN | Dark enterprise | `SocLayout` |
| AUDITOR | Dark forensic | `SocLayout` |

Employees never see SOC analytics, ML pages, or other-user investigation data.
Analysts land on `/soc`. Admins land on `/admin`. Auditors land on `/auditor`.
Auditor mutation buttons remain hidden.
