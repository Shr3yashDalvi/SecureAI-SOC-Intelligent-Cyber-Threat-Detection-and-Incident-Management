# Actors and RBAC

**Phase:** 0 — frozen role model. Four main roles only.

Authorisation must be enforced in FastAPI. Hiding a button in React is **not** authorisation.

---

## 1. Roles (frozen)

### EMPLOYEE

Can:

- authenticate;
- access permitted company resources;
- view permitted files;
- download permitted files;
- view their own security/account activity.

Cannot:

- view other users’ SOC queues;
- manage detection rules;
- change roles;
- resolve incidents;
- read full audit logs (unless the same data appears on their own activity page).

### SECURITY_ANALYST

Can:

- view security events;
- view alerts;
- investigate incidents;
- view ML/rule explanations;
- add incident notes;
- mark false positives;
- change permitted incident statuses;
- resolve incidents.

Cannot:

- assign roles or manage users (Admin function);
- unilaterally execute critical destructive response actions without Admin approval / safe simulation policy;
- change system-wide detection-rule configuration (Admin function), unless a later phase explicitly grants a limited exception.

### ADMIN

Can:

- manage users;
- assign roles;
- manage detection rules;
- lock/unlock accounts;
- approve important security actions;
- view all SOC information.

Admin is the privileged operator of the demo organisation and SOC configuration. Admin still must not see plaintext passwords.

### AUDITOR

Can:

- read audit logs;
- read incident history;
- view reports.

Has **no operational write privileges** unless a later requirement explicitly adds a narrow exception. Auditors do not assign incidents, change rules, lock accounts, or resolve cases.

---

## 2. RBAC matrix (Version 1)

Legend: **Y** = allowed, **N** = not allowed, **Own** = own user only, **A** = allowed with approval / simulation policy.

| Capability | EMPLOYEE | SECURITY_ANALYST | ADMIN | AUDITOR |
| --- | --- | --- | --- | --- |
| Login / logout | Y | Y | Y | Y |
| View own activity | Y | Y | Y | Y |
| List/view/download permitted files | Y | Y | Y | N |
| Attempt restricted resource (event still recorded) | Y | Y | Y | N |
| View all security events | N | Y | Y | N |
| View alerts | N | Y | Y | N |
| View incidents | N | Y | Y | History read |
| Add incident notes | N | Y | Y | N |
| Assign incident | N | Y | Y | N |
| Mark false positive | N | Y | Y | N |
| Change incident status (permitted transitions) | N | Y | Y | N |
| Resolve / close incident | N | Y | Y | N |
| View ML / rule / risk explanations | N | Y | Y | N |
| Manage users | N | N | Y | N |
| Assign roles | N | N | Y | N |
| Manage detection rules | N | N | Y | N |
| Lock / unlock accounts | N | N | Y | N |
| Approve critical response actions | N | N | Y | N |
| Recommend response actions | N | Y | Y | N |
| Execute critical actions automatically from ML | N | N | N | N |
| Read audit logs | N | Limited if needed for investigation | Y | Y |
| View reports | N | Y | Y | Y |
| Write operational SOC changes | N | Incidents only | Y | N |

“History read” for Auditor means read-only incident history, not changing status.

---

## 3. Portal vs SOC

| Surface | Primary roles |
| --- | --- |
| Demo employee / company portal | `EMPLOYEE` (and Admin for portal administration) |
| Administrator portal functions | `ADMIN` |
| SOC dashboard (events, alerts, incidents) | `SECURITY_ANALYST`, `ADMIN` |
| Audit / reports | `AUDITOR`, `ADMIN`, analyst as needed for work |

A person has one primary demo role in Version 1. Phase 1 may allow a user to hold a single role via `user_roles` without inventing extra named roles.

---

## 4. Security rule for UI

Frontend may hide routes and actions for usability.  
Backend must reject unauthorised API calls with an appropriate error.  
Never trust `role` sent by the client as the source of truth; derive it from the authenticated session/token on the server.
