# Data Flow and Module Contracts

Single codebase. Contracts are software boundaries, not team handoffs.

---

## 1. Module contracts

### React ↔ FastAPI

- HTTPS JSON to `/api/v1`.
- Authorization: Bearer access token.
- React sends user actions; FastAPI returns state. React does not compute risk.

### FastAPI ↔ PostgreSQL

- SQLAlchemy only from persistence/services.
- No SQL from the frontend.

### Event processing ↔ rule engine

- Input: stored event + feature snapshot.
- Output: list of `rule_results` and contribution scores.

### Event processing ↔ ML module

- Input: feature vector in `ml-contract.md`.
- Output: Random Forest and Isolation Forest payloads or `UNAVAILABLE`.
- Preprocessing must match training.

### Detection ↔ risk engine

- Input: `ml_score`, `anomaly_score`, `rule_score`, `behaviour_score`, availability flags.
- Output: `risk_assessments` row.

### Risk engine ↔ alert service

- Input: display score and band.
- Output: optional alert; suspicious flag for MEDIUM.

### Alert service ↔ incident service

- CRITICAL: create incident from alert.
- HIGH: incident only after escalate.

### FastAPI ↔ WebSocket client

- Push `ALERT_CREATED`, `INCIDENT_CREATED`, `DETECTOR_UNAVAILABLE`.
- Client refreshes REST detail views.

---

## 2. DFD level 1

```text
User activity
    → Event collection
    → Validation
    → Detection
    → Risk
    → Alert
    → Incident
    → Audit / reporting
```

```mermaid
flowchart TD
  U[User activity in React] --> API[FastAPI collection]
  API --> V[Validate and store]
  V --> D[Detection]
  D --> R[Risk engine]
  R --> A[Alert policy]
  A --> I[Incident policy]
  I --> AU[Audit and reports]
  V --> PG[(PostgreSQL)]
  D --> PG
  R --> PG
  A --> PG
  I --> PG
  AU --> PG
```

---

## 3. DFD level 2 — detection

```text
Security event
    → Feature builder
    → Rules | Random Forest | Isolation Forest | Behaviour
    → Risk engine
```

```mermaid
flowchart TD
  E[Security event] --> F[Feature builder]
  F --> RU[Rule engine]
  F --> RF[Random Forest]
  F --> IF[Isolation Forest]
  F --> B[Behaviour analysis]
  RU --> R[Risk engine]
  RF --> R
  IF --> R
  B --> R
```

If RF or IF is unavailable, remaining branches still feed the risk engine with renormalized weights.

---

## 4. Authentication flow

```text
React
    → FastAPI
    → PostgreSQL
    → JWT
    → React
```

```mermaid
sequenceDiagram
  participant UI as React
  participant API as FastAPI
  participant DB as PostgreSQL
  UI->>API: POST /auth/login
  API->>DB: Load user, verify Argon2
  API->>DB: Insert user_sessions
  API-->>UI: access JWT + refresh token
  UI->>API: Authorization Bearer
  API->>DB: Load role and session
  API-->>UI: Resource or 401/403
```

---

## 5. EMP-104 demo path

```text
Security events
    → Rules
    → ML
    → Anomaly
    → Behaviour
    → Risk
    → Alert
    → Incident
    → Investigation
    → Response (approve or simulate)
    → Audit
```

Do not hard-code the numeric score.

---

## 6. Future-scope exclusion

Kafka, Redis, blockchain, threat intelligence, automatic retraining, multi-tenant SaaS, cloud scaling, packet inspection and an investigation assistant stay out of this flow.
