# SecureAI SOC: Intelligent Cyber Threat Detection and Incident Management

**Current Development Status: Phase 1 — Detailed Requirements and System Design**

SecureAI SOC is a final-year Information Technology project. It is a prototype security operations system that collects application security events from a demo company portal, analyses them with rules, machine learning, anomaly detection and user-behaviour analysis, calculates a risk score, and manages alerts and incidents.

The software is **not implemented yet**. Phase 0 freezes the project scope, architecture, module boundaries and technical contracts. Phase 1 specifies detailed behaviour, APIs, data stores and tests. FastAPI routes, React screens, PostgreSQL tables, JWT, trained models, WebSockets and Docker images remain **planned**.

```text
Academic Project Team:
Four members

Implementation:
Single-developer codebase
```

---

## Problem

Modern organisations generate large volumes of security-related application events such as login attempts, device changes, unusual login locations, access to restricted resources, file downloads and account changes. Manually monitoring these events is inefficient and may delay detection of:

```text
BRUTE_FORCE
SUSPICIOUS_LOGIN
UNAUTHORIZED_ACCESS
MASS_DOWNLOAD
POSSIBLE_DATA_EXFILTRATION
POSSIBLE_ACCOUNT_TAKEOVER
```

## Proposed solution

```text
Collect events → validate → store → security rules → machine learning
→ anomaly detection → user behaviour analysis → risk score
→ alert → incident → investigation → resolution → audit history
```

Version 1 monitors authentication, access-control and file-activity events from the demo company portal. It does not claim to detect every cyber attack.

## Current project phase

**Phase 1 — Detailed Requirements and System Design**

See `PROJECT_STATUS.md`, `docs/phase-0/` and `docs/phase-1/`.

## Version 1 scope

In scope: four roles (`EMPLOYEE`, `SECURITY_ANALYST`, `ADMIN`, `AUDITOR`), the frozen event and threat catalogues, prototype risk scoring, SOC alert/incident workflow, and later local Docker deployment.

Out of Version 1: network IDS product features, Kafka, Redis, threat-intelligence feeds, automatic retraining, multi-tenant SaaS, paid cloud, blockchain audit, investigation assistant, Spring Boot/Java. Details: `docs/phase-0/FUTURE_SCOPE.md`.

## High-level architecture

```text
React  →  FastAPI  →  Rules / ML / Behaviour / Risk  →  PostgreSQL  →  Alerts  →  Incidents
```

The React app talks only to FastAPI (REST and later WebSocket notifications). It never talks to PostgreSQL. FastAPI is the **only** application backend.

Diagrams: `docs/phase-0/ARCHITECTURE.md`, `docs/phase-1/data-flow.md`.

## Technology stack (frozen)

| Area | Choices |
| --- | --- |
| Frontend | React, TypeScript, Vite, Material UI, Recharts, Axios, React Router, React Hook Form, Zod |
| Backend | Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy, Alembic, JWT, Argon2, FastAPI WebSockets |
| Database | PostgreSQL |
| ML | pandas, NumPy, scikit-learn, Random Forest, Isolation Forest, SHAP, joblib, Jupyter |
| Quality | pytest, HTTPX, Vitest, React Testing Library, Postman, pgAdmin |
| Version 1 deploy | Docker, Docker Compose, local-first (no paid cloud required) |

There is **no Spring Boot** and **no Java** backend.

## Academic team

| Member | Presentation area |
| --- | --- |
| **Shreyash** | Machine learning, data preparation, Random Forest, Isolation Forest, SHAP |
| **Avdhoot** | Authentication, JWT, RBAC, account protection, security rules |
| **Arya** | FastAPI, PostgreSQL, event pipeline, risk, alerts, incidents, reports |
| **Ananya** | React portal, SOC dashboard, charts, reports, API client |

All implementation lives in this single repository and is maintained as one codebase.

## Planned development phases

| Phase | Focus |
| --- | --- |
| **0** | Scope freeze and repository foundation |
| **1 (current)** | Detailed requirements and system design |
| **2** | Project foundation and database setup |
| Later | Backend, frontend, detection, ML, tests, local Docker |

## Repository structure

```text
├── .cursor/rules/
├── backend/           FastAPI app (not implemented)
├── frontend/          React app (not implemented)
├── ml/                Models and notebooks (not implemented)
├── docs/phase-0/      Scope freeze
├── docs/phase-1/      Detailed design
├── scripts/
├── tests/
├── .gitignore
├── README.md
└── PROJECT_STATUS.md
```

## Optional local Git backup

Automatic commit/push on saved, stable file changes (debounced, not per keystroke) can be started manually. See `docs/AUTO_GIT_PUSH.md`. Do not assume it is running.

## Documentation index

### Phase 0

- `docs/phase-0/PROJECT_SCOPE.md`
- `docs/phase-0/EVENT_CATALOG.md`
- `docs/phase-0/THREAT_CATALOG.md`
- `docs/phase-0/RISK_SCORING.md`
- `docs/phase-0/ARCHITECTURE.md`
- `docs/phase-0/FUTURE_SCOPE.md`

### Phase 1

- `docs/phase-1/requirements.md`
- `docs/phase-1/authentication-design.md`
- `docs/phase-1/access-control.md`
- `docs/phase-1/event-model.md`
- `docs/phase-1/detection-rules.md`
- `docs/phase-1/ml-contract.md`
- `docs/phase-1/risk-engine.md`
- `docs/phase-1/alert-design.md`
- `docs/phase-1/incident-design.md`
- `docs/phase-1/database-design.md`
- `docs/phase-1/api-design.md`
- `docs/phase-1/frontend-design.md`
- `docs/phase-1/data-flow.md`
- `docs/phase-1/audit-design.md`
- `docs/phase-1/configuration.md`
- `docs/phase-1/error-handling.md`
- `docs/phase-1/test-plan.md`
- `docs/phase-1/traceability.md`
- `docs/phase-1/development-order.md`
- `docs/phase-1/phase-1-checklist.md`
