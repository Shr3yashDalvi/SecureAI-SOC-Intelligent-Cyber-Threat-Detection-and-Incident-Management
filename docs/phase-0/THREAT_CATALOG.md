# Threat Catalogue

**Phase:** 0 — Version 1 detects **only** the six primary threats below.

A **threat** is a suspicious pattern inferred from one or more **events**.  
Version 1 does **not** detect every cybersecurity attack.

Rule thresholds shown here are **initial examples**. They should become configurable. They are not universal industry standards.

---

## 1. Brute force

**Idea:** Repeated failed authentication in a short window.

**Example rule:**

```text
More than 10 failed login attempts within 5 minutes
```

**Typical events:** `LOGIN_FAILED` (possibly followed by `ACCOUNT_LOCKED` or `LOGIN_SUCCESS`).

**Signals:** Rule engine (primary), Random Forest (labelled brute-force patterns), behaviour (deviation from normal failure rate), Isolation Forest if the burst is unusual for that user/system.

---

## 2. Suspicious login

**Idea:** Successful or attempted login that combines unusual context.

**Example combination:**

```text
Off-hours login
+
unknown device
+
new/unusual location
```

**Typical events:** `OFF_HOURS_LOGIN`, `UNKNOWN_DEVICE_LOGIN`, `NEW_LOCATION_LOGIN`, `LOGIN_SUCCESS`.

**Signals:** Rule correlation, behaviour baseline (hours/device/location), ML classification if labelled, anomaly score if rare.

---

## 3. Unauthorized access

**Idea:** A principal uses or attempts a resource they are not permitted to use.

**Example rule:**

```text
EMPLOYEE attempts to access an ADMIN-only resource.
```

**Typical events:** `ADMIN_ACCESS_ATTEMPT`, `RESTRICTED_RESOURCE_ACCESS`.

**Signals:** Rule engine (RBAC comparison is deterministic), ML if labelled, behaviour if the resource is atypical for that user.

---

## 4. Mass download activity

**Idea:** File-download volume substantially above the employee’s baseline or a configured threshold.

**Example:**

```text
File-download activity is substantially above the employee's baseline or configured threshold.
```

**Typical events:** `FILE_DOWNLOAD`, `MASS_FILE_DOWNLOAD`.

**Signals:** Behaviour baseline (for EMP-104 the demo baseline is 8 downloads/day), rules for hard thresholds, anomaly detection, ML if labelled.

---

## 5. Possible data exfiltration

**Idea:** Large or abnormal access/download activity involving confidential or restricted files.

**Example:**

```text
Large or abnormal access/download activity involving confidential or restricted files.
```

**Typical events:** `SENSITIVE_FILE_ACCESS`, `FILE_DOWNLOAD`, `MASS_FILE_DOWNLOAD`.

**Signals:** Rules on classification + volume, behaviour deviation, anomaly, ML if labelled.

This is a **possible** exfiltration indicator for the prototype, not proof that data left the organisation.

---

## 6. Possible account takeover

**Idea:** A correlated sequence suggesting an attacker guessed/used credentials and then abused the session.

**Example sequence:**

```text
Many failed logins
+
successful unusual login
+
unknown device
+
new location
+
restricted access attempt
+
abnormal downloads
```

**Typical events:** `LOGIN_FAILED`, `LOGIN_SUCCESS`, `UNKNOWN_DEVICE_LOGIN`, `NEW_LOCATION_LOGIN`, `OFF_HOURS_LOGIN`, `ADMIN_ACCESS_ATTEMPT` / `RESTRICTED_RESOURCE_ACCESS`, `MASS_FILE_DOWNLOAD` / `SENSITIVE_FILE_ACCESS`.

**Signals:** All four Version 1 methods. This threat is **correlation-heavy**; a single failed login is not an account takeover.

---

## 7. Mapping to detection methods

| Threat | Rules | Random Forest | Isolation Forest | Behaviour |
| --- | --- | --- | --- | --- |
| Brute force | Yes | Yes (labelled) | Supporting | Supporting |
| Suspicious login | Yes | Yes (labelled) | Supporting | Yes |
| Unauthorized access | Yes (primary) | Supporting | Supporting | Supporting |
| Mass download | Yes | Supporting | Supporting | Yes |
| Possible data exfiltration | Yes | Supporting | Supporting | Yes |
| Possible account takeover | Yes (sequence) | Yes (labelled) | Yes | Yes |

“Supporting” means the signal may contribute to the combined risk score even if a deterministic rule is the clearest explanation.

---

## 8. Example rule list (initial)

```text
>10 failed logins in 5 minutes
Employee attempts admin-only endpoint
Unknown device
Off-hours login
Mass file-download threshold exceeded
Sensitive resource accessed without permission
```

Additional correlation rules for account takeover may combine the above. Do not treat this list as exhaustive of all future rules; it is the Version 1 starting set.
