# Access Control

Authorisation is enforced in FastAPI. React may hide menus for usability. Hidden UI is not a security control.

Roles (frozen):

```text
EMPLOYEE
SECURITY_ANALYST
ADMIN
AUDITOR
```

Each Version 1 user has exactly one role via `user_roles`.

---

## 1. HTTP rules

| Condition | Status |
| --- | --- |
| Missing, expired, revoked or invalid authentication | 401 |
| Authenticated but not permitted | 403 |

Do not trust a `role` field on the request body.

---

## 2. Permission matrix

Legend: **Y** allowed, **N** denied, **Own** self only, **R** read-only, **A** allowed with admin approval or safe simulation.

| Capability | EMPLOYEE | SECURITY_ANALYST | ADMIN | AUDITOR |
| --- | --- | --- | --- | --- |
| Login | Y | Y | Y | Y |
| Logout / logout all own sessions | Y | Y | Y | Y |
| View own activity | Own | Own | Own | Own |
| List/view/download permitted files | Y | Y | Y | N |
| Attempt admin-only resource | 403 + event | if permitted by role | Y | 403 + event |
| View all security events | N | Y | Y | N |
| View alerts | N | Y | Y | N |
| Acknowledge alerts | N | Y | Y | N |
| Escalate HIGH alert to incident | N | Y | Y | N |
| View incidents | N | Y | Y | R |
| Investigate incidents / add notes | N | Y | Y | N |
| Assign incidents | N | Y | Y | N |
| Mark false positive | N | Y | Y | N |
| Resolve incidents | N | Y | Y | N |
| Recommend response actions | N | Y | Y | N |
| Approve response actions | N | N | Y | N |
| Execute destructive action from ML alone | N | N | N | N |
| Manage users | N | N | Y | N |
| Assign roles | N | N | Y | N |
| Manage detection rules | N | R | Y | N |
| Lock / unlock accounts | N | N | Y | N |
| View global audit logs | N | N | Y | Y |
| View incident audit timeline | N | Y | Y | Y |
| View reports | N | Y | Y | Y |
| View SOC dashboard | N | Y | Y | R |
| Admin file management | N | N | Y | N |

Auditor dashboard is read-only counts/charts with no alert/incident mutation.

---

## 3. Surface mapping

| Surface | Routes | Roles |
| --- | --- | --- |
| Login | `/login` | Unauthenticated |
| Employee portal | `/employee/*` | `EMPLOYEE`, `ADMIN` (admin may use portal for demo) |
| SOC | `/dashboard`, `/events`, `/alerts`, `/incidents` | `SECURITY_ANALYST`, `ADMIN` (auditor: reports/dashboard read-only) |
| Administration | `/admin/*` | `ADMIN` |
| Audit / reports | `/audit-logs`, `/reports`, `/model-monitoring` | `AUDITOR`, `ADMIN`; analyst: reports + model monitoring read |

`SECURITY_ANALYST` does not manage users or rule configuration (write).

---

## 4. Resource classes for detection

| Resource pattern | Minimum role |
| --- | --- |
| `/api/v1/auth/*` login/refresh | Public for login/refresh; logout requires auth |
| `/api/v1/files` employee operations | Authenticated portal roles |
| `/api/v1/admin/*` or `/admin/users` | `ADMIN` |
| `/api/v1/alerts/*`, `/api/v1/incidents/*` writes | `SECURITY_ANALYST` or `ADMIN` |
| `/api/v1/audit` | `ADMIN` or `AUDITOR` |

An `EMPLOYEE` call to an `ADMIN`-only route must:

1. return 403;
2. write `ADMIN_ACCESS_ATTEMPT`;
3. run detection (`UNAUTHORIZED_ACCESS`).

---

## 5. Frontend rule

Route guards in React Router prevent accidental navigation. FastAPI still authorises every request. A modified JWT `role` claim cannot grant `ADMIN` if `user_roles` disagrees.
