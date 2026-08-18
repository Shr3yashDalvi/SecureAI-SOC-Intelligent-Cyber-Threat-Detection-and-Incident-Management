# Architecture

**Phase:** 0 — high-level design only. No application services are implemented in this phase.

**Backend:** FastAPI only. **No Spring Boot. No Java.**

---

## 1. System context

SecureAI SOC Version 1 is a local-first prototype:

- A **React** demo portal and SOC UI generate and display activity.
- **FastAPI** is the only application backend.
- **PostgreSQL** stores users, events, detections, alerts, incidents and audit data.
- Detection is modular: rules, Random Forest, Isolation Forest, behaviour, then combined risk.
- **WebSockets** push SOC notifications to connected clients. Detections are not computed in the browser.

```mermaid
flowchart LR
  subgraph Client
    React[React + TypeScript UI]
  end
  subgraph Backend
    FastAPI[FastAPI]
    Rules[Rule engine]
    ML[Random Forest and Isolation Forest]
    UBA[User behaviour analysis]
    Risk[Risk scoring]
  end
  subgraph Data
    PG[(PostgreSQL)]
  end
  subgraph SOC
    Alerts[Alerts]
    Incidents[Incidents]
  end
  React -->|REST HTTPS| FastAPI
  React -->|WebSocket notifications| FastAPI
  FastAPI --> Rules
  FastAPI --> ML
  FastAPI --> UBA
  Rules --> Risk
  ML --> Risk
  UBA --> Risk
  FastAPI --> PG
  Risk --> Alerts
  Alerts --> Incidents
```

---

## 2. Logical layers

| Layer | Responsibility | Must not |
| --- | --- | --- |
| React UI | Render portal + SOC, collect user input, display API/WebSocket data | Access PostgreSQL, own detection/risk logic, treat hidden menus as security |
| FastAPI API | Authn/z, validation, orchestration, WebSockets | Embed undeclared business rules only in route handlers long-term |
| Persistence | SQLAlchemy models, Alembic, PostgreSQL access | Be called from the frontend |
| Detection modules | Rules, ML inference adapters, behaviour baselines | Silently execute destructive responses |
| Risk module | Combine four scores, apply bands | Use unpublished “accuracy” constants |
| SOC module | Alerts, incidents, notes, recommended actions | Auto-lock accounts from ML score alone |

---

## 3. Request path (conceptual)

```text
React
→ FastAPI
→ Rules / ML / Behaviour / Risk
→ PostgreSQL
→ Alerts
→ Incidents
```

1. Portal action occurs (login, file download, restricted URL, …).
2. FastAPI authenticates/authorises and records a **security event**.
3. The event pipeline evaluates rules, ML, anomaly and behaviour modules.
4. Risk scoring produces a 0–100 score and band.
5. Policy stores the event, optionally flags suspicious activity, creates an **alert**, and for CRITICAL also an **incident**.
6. PostgreSQL persists the records.
7. WebSocket notifications inform SOC views.

---

## 4. WebSocket notification flow (conceptual)

```mermaid
sequenceDiagram
  participant UI as React SOC dashboard
  participant API as FastAPI
  participant Det as Detection and risk
  participant DB as PostgreSQL
  UI->>API: REST actions and WS subscribe
  API->>Det: New security event
  Det->>API: Risk band HIGH or CRITICAL
  API->>DB: Store event, alert, incident
  API-->>UI: WebSocket: alert or incident created
  UI->>API: REST: investigate, notes, status
```

WebSockets notify; they are not a substitute for REST investigation APIs.  
Phase 0 does not implement the socket server.

---

## 5. ML placement

- Training and notebooks live under `ml/` (later phases).
- Inference is invoked from the backend pipeline with the **same preprocessing** used in training.
- Outputs: classification score/class/model version, plus a **normalized** anomaly risk score 0–100.
- SHAP explanations are for analyst display, not for auto-enforcement.

---

## 6. Deployment (Version 1)

- Docker and Docker Compose, local-first.
- Paid cloud resources are not required.
- Compose files are **not** created in Phase 0.

---

## 7. Non-goals in this architecture

- React talking directly to PostgreSQL
- A second application backend (Spring Boot or otherwise)
- Kafka/Redis as Version 1 runtime dependencies
- Blockchain verification or an AI investigator in Version 1
