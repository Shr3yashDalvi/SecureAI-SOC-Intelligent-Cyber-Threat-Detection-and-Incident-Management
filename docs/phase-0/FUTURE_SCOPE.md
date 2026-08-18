# Future Scope

**Phase:** 0 — keep the following **out of Version 1 implementation**.

Version 1 is limited to the demo company portal events, six threats, four detection signals, PostgreSQL, FastAPI, React, and local Docker (when implementation phases begin).

---

## 1. Future-scope events

These event types must not be treated as Version 1 raw events.

### Network

```text
NETWORK_CONNECTION
PORT_SCAN
HIGH_TRAFFIC
DOS_PATTERN
SUSPICIOUS_PORT
REPEATED_CONNECTION_FAILURE
```

### API security

```text
API_REQUEST
API_AUTH_FAILURE
HIGH_REQUEST_RATE
RESTRICTED_API_ACCESS
```

### Identity / privilege

```text
ADMIN_PRIVILEGE_GRANTED
MFA_CHANGED
TOKEN_CREATED
SUSPICIOUS_PASSWORD_RESET
PRIVILEGE_ESCALATION
```

### Database / data

```text
DATABASE_BULK_READ
DATABASE_DELETE
LARGE_EXPORT
EXTERNAL_DATA_TRANSFER
```

---

## 2. Advanced future capabilities

- Kafka streaming
- Redis
- Threat-intelligence feeds
- Automatic model retraining
- Multi-tenant SaaS
- Cloud deployment (paid cloud is not required for Version 1)
- Blockchain-based tamper-evident audit verification
- AI investigation assistant

---

## 3. Boundary rule for later agents

If a task is labelled Version 1, do not add the items in this file “while we are here.”

If a teammate needs a future item for a paper’s “future work” chapter, document it here rather than implementing it.

Public datasets such as UNSW-NB15 remain allowed as **ML research inputs** in Version 1; turning the live product into a network IDS is still future scope.
