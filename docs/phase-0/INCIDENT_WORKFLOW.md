# Incident Workflow and Response Policy

**Phase:** 0 — operational freeze for Version 1 SOC cases.

Related: `RISK_SCORING.md` (bands and formula), `THREAT_CATALOG.md` (what may raise risk).

---

## 1. Event → alert → incident (initial policy)

```text
SAFE / LOW
→ store event

MEDIUM
→ store + show as suspicious

HIGH
→ create alert

CRITICAL
→ create alert + incident
```

An **alert** is a notification that risk exceeded a threshold.  
An **incident** is a case for serious / high-confidence suspicious activity.

Do not automatically create an incident for every event. Harmless `LOGIN_SUCCESS` traffic in-band stays stored (and may appear in activity views) without opening a case.

Exact numeric thresholds may later become configurable. Until then, use the bands in `RISK_SCORING.md`.

---

## 2. Incident statuses (frozen)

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

### Primary path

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

Phase 1 may add validation so illegal jumps (for example `NEW` → `CLOSED` with no investigation) are rejected or require Admin override. Phase 0 freezes the names and the two intended paths.

---

## 3. Analyst actions (Version 1)

- View related events
- View risk breakdown (four signal scores + final score + band)
- View triggered rules
- View ML output (class, score, model version — not invented accuracy)
- Add notes
- Assign incident
- Mark false positive
- Recommend response
- Resolve incident

`AUDITOR` may read history and reports but does not perform these write actions.

---

## 4. Recommended response actions (Version 1)

The system may **recommend**:

```text
LOCK_ACCOUNT
REVOKE_SESSIONS
FORCE_PASSWORD_RESET
BLOCK_IP
RESTRICT_FILE_ACCESS
ESCALATE_INCIDENT
```

### Approval / simulation policy (mandatory)

Critical or destructive actions must **not** automatically execute solely because an ML model produced a high score.

For this college prototype, important actions must either:

- require **ADMIN approval**, or
- be **simulated safely** (recorded as if executed, without causing uncontrolled harm).

Account lock/unlock is an Admin capability. A CRITICAL score can **recommend** `LOCK_ACCOUNT`; it must not silently lock the user by itself.

---

## 5. Conceptual flow

```mermaid
flowchart TD
  E[Security events stored] --> D[Rules + ML + Anomaly + Behaviour]
  D --> R[Combined risk score]
  R --> B{Risk band}
  B -->|SAFE / LOW| S[Store only]
  B -->|MEDIUM| M[Store and show suspicious]
  B -->|HIGH| A[Create alert]
  B -->|CRITICAL| AI[Create alert and incident]
  A --> Q[Analyst queue]
  AI --> Q
  Q --> I[Investigate]
  I --> FP[False positive then closed]
  I --> C[Confirm, contain, resolve, close]
  C --> AP[Admin approves or simulates response]
```

---

## 6. Audit

Status changes, notes, assignments, approvals and simulated/executed responses belong in incident records plus `audit_logs` (conceptual entity). Analysts and auditors must be able to reconstruct who did what and when.
