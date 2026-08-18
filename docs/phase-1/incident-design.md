# Incident Design

An **incident** is a security case for serious activity. Version 1 auto-creates an incident when risk is CRITICAL. HIGH alerts can be escalated manually.

---

## 1. Fields

| Field | Meaning |
| --- | --- |
| `id` | Internal primary key |
| `incident_code` | Public id, for example `INC-3001` |
| `alert_id` | FK to the originating alert |
| `title` | Short summary, for example `Possible account takeover — EMP-104` |
| `description` | Initial system-generated narrative plus analyst edits |
| `threat_type` | Version 1 threat code or `MULTIPLE` |
| `severity` | `HIGH` or `CRITICAL` |
| `risk_score` | Display score at creation (later updates recorded in notes/timeline) |
| `assigned_to` | Analyst user id or null |
| `status` | Frozen status enum |
| `created_at` | Timestamp |
| `updated_at` | Timestamp |
| `resolved_at` | Set when entering `RESOLVED` |

---

## 2. Statuses

```text
NEW
ASSIGNED
UNDER_INVESTIGATION
CONFIRMED_THREAT
FALSE_POSITIVE
CONTAINED
RESOLVED
CLOSED
```

### Confirmed-threat path

```text
NEW
→ ASSIGNED
→ UNDER_INVESTIGATION
→ CONFIRMED_THREAT
→ CONTAINED
→ RESOLVED
→ CLOSED
```

### False-positive path

```text
NEW
→ ASSIGNED
→ UNDER_INVESTIGATION
→ FALSE_POSITIVE
→ CLOSED
```

`ASSIGNED` may be skipped if the creator assigns in the same step (`NEW` → `UNDER_INVESTIGATION` with `assigned_to` set is allowed).

---

## 3. Valid transitions

| From | Allowed next |
| --- | --- |
| NEW | ASSIGNED, UNDER_INVESTIGATION |
| ASSIGNED | UNDER_INVESTIGATION |
| UNDER_INVESTIGATION | CONFIRMED_THREAT, FALSE_POSITIVE |
| CONFIRMED_THREAT | CONTAINED |
| CONTAINED | RESOLVED |
| FALSE_POSITIVE | CLOSED |
| RESOLVED | CLOSED |
| CLOSED | none |

### Invalid (return 409 `INVALID_TRANSITION`)

- `NEW` → `CLOSED`, `RESOLVED`, `FALSE_POSITIVE`, `CONTAINED`
- `UNDER_INVESTIGATION` → `CLOSED`
- `FALSE_POSITIVE` → `CONFIRMED_THREAT` or `CONTAINED`
- `CONFIRMED_THREAT` → `FALSE_POSITIVE`
- `CLOSED` → any other status
- Any reverse jump such as `RESOLVED` → `UNDER_INVESTIGATION`

Version 1 does not reopen closed incidents. A new incident may be created if activity continues.

---

## 4. Analyst actions

- View related events
- View risk breakdown (ML, anomaly, rule, behaviour, final)
- View triggered rules
- View ML output (class, scores, version — never invented accuracy)
- Add notes
- Assign
- Mark false positive (only from `UNDER_INVESTIGATION`)
- Recommend response actions
- Resolve (only from `CONTAINED` on the threat path)

`AUDITOR` may read; cannot assign, note, or resolve.

---

## 5. Response actions

Possible codes:

```text
LOCK_ACCOUNT
REVOKE_SESSIONS
FORCE_PASSWORD_RESET
BLOCK_IP
RESTRICT_FILE_ACCESS
ESCALATE_INCIDENT
```

Stored on `incident_actions`:

```text
action_type, recommended_by, status (RECOMMENDED | APPROVED | REJECTED | SIMULATED | EXECUTED),
approved_by, executed_at, details
```

### Approval policy

Destructive or security-sensitive actions must **not** run automatically because Random Forest or Isolation Forest produced a high score.

Version 1:

1. Analyst recommends an action.
2. `ADMIN` approves or rejects.
3. On approval, the default is **safe simulation** (`SIMULATED`): write audit + intended effect without calling a real firewall.
4. Account lock/session revoke/password flag may be **executed** in the demo database only after explicit admin approval (still never ML-only).

`BLOCK_IP` is always simulated in Version 1 (no network appliance).

---

## 6. Incident detail (UI contract)

```text
Incident header
  Incident ID, threat, severity, status, assigned analyst

Risk breakdown
  ML score, anomaly score, rule score, behaviour score, final display score

Related events
Triggered rules
ML explanation (SHAP when available later; otherwise feature table / rule text)

Investigation notes
Response actions
Audit timeline
```

---

## 7. Official demo expectation

EMP-104 attack sequence should produce **high or critical** combined risk if detectors fire as designed. If display score is CRITICAL, an alert **and** incident are created. Do not force a score of 94 unless the pipeline calculates it.
