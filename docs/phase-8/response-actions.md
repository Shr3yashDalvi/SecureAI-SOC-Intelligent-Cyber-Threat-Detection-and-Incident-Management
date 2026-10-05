# Phase 8 — Response Actions

Approved types:

```text
LOCK_ACCOUNT
REVOKE_SESSIONS
FORCE_PASSWORD_RESET
BLOCK_IP
RESTRICT_FILE_ACCESS
ESCALATE_INCIDENT
```

Statuses: `RECOMMENDED`, `APPROVED`, `REJECTED`, `SIMULATED`, `EXECUTED`.

Version 1 default: analysts recommend; admin approval uses **safe simulation**. Actions are not executed automatically because PRE-ML (or later ML) risk is high. `BLOCK_IP` is always simulated.
