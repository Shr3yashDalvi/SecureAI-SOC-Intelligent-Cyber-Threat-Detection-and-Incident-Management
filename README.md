# SecureAI SOC: Intelligent Cyber Threat Detection and Incident Management

**Current Development Status: Phase 0 — Scope Freeze**

SecureAI SOC is a four-member final-year Information Technology project. It is a prototype security operations system that collects application security events from a demo company portal, analyses them with rules, machine learning, anomaly detection and user-behaviour analysis, calculates a risk score, and manages alerts and incidents.

This repository is **not** an implemented product yet. Phase 0 freezes scope, architecture and team contracts. FastAPI routes, React screens, PostgreSQL tables, JWT, trained models, WebSockets and Docker images are **planned**, not delivered.

---

## Problem

Modern organisations generate large volumes of security-related application events such as login attempts, device changes, restricted-resource access and file downloads. Manually monitoring these events is inefficient and may delay detection of threats such as brute-force attacks, account takeover, unauthorised access and data exfiltration.

## Proposed solution

SecureAI SOC will:

- collect Version 1 portal events in a consistent schema;
- distinguish **events**, **threats**, **alerts** and **incidents**;
- detect six frozen Version 1 threats (not every cyber attack);
- combine Random Forest, Isolation Forest, a rule engine and behaviour analysis;
- score risk with a **configurable prototype** formula;
- support investigation, recommended response (with Admin approval or safe simulation) and audit history.

## Current project phase

**Phase 0 — Project Scope Freeze and Repository Foundation**

See `PROJECT_STATUS.md` and `docs/phase-0/`.

## Version 1 scope

Version 1 focuses on authentication, access-control and file-activity events from **our own demo company portal** (an event source, not an HR/payroll system).

In scope: four roles (`EMPLOYEE`, `SECURITY_ANALYST`, `ADMIN`, `AUDITOR`), the frozen event and threat catalogues, prototype risk scoring, SOC alert/incident workflow, and later local Docker deployment.

Out of Version 1: network IDS product features, Kafka, Redis, threat-intelligence feeds, automatic retraining, multi-tenant SaaS, paid cloud, blockchain audit, AI investigator, Spring Boot/Java. Details: `docs/phase-0/FUTURE_SCOPE.md`.

## High-level architecture

```text
React  →  FastAPI  →  Rules / ML / Behaviour / Risk  →  PostgreSQL  →  Alerts  →  Incidents
```

The React app talks only to FastAPI (REST + conceptual WebSockets). It never talks to PostgreSQL. FastAPI is the **only** application backend.

Diagram and layering: `docs/phase-0/ARCHITECTURE.md`.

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

## Team responsibilities

| Member | Owns |
| --- | --- |
| **Shreyash** | ML, data preparation, Random Forest, Isolation Forest, SHAP, ML integration |
| **Avdhoot** | FastAPI auth/security, JWT, RBAC, account protection, security rules, audit-security logic |
| **Arya** | Core FastAPI, SQLAlchemy, PostgreSQL, Alembic, event pipeline, risk, alerts, incidents, reports, WebSockets |
| **Ananya** | React + TypeScript, employee portal, SOC dashboard, charts, reports, API/WebSocket client |

Full matrix: `docs/phase-0/TEAM_ROLES.md`.

## Planned development phases

| Phase | Focus |
| --- | --- |
| **0 (current)** | Scope freeze, docs, repo foundation, Cursor rules, Git workflow |
| **1** | Requirements validation and detailed design |
| Later | Implementation of backend, frontend, ML, detection, SOC, tests, local Docker |

## Repository structure

```text
├── .cursor/rules/     Cursor project rules
├── backend/           FastAPI app (not implemented in Phase 0)
├── frontend/          React app (not implemented in Phase 0)
├── ml/                Datasets, notebooks, models (not implemented in Phase 0)
├── docs/phase-0/      Frozen Phase 0 specification
├── scripts/           Helper scripts (including optional auto Git push)
├── tests/             Project tests (not implemented in Phase 0)
├── .gitignore
├── README.md
└── PROJECT_STATUS.md
```

## Optional local Git backup

Automatic commit/push on **saved, stable file changes** (debounced, not per keystroke) can be started manually. See `docs/AUTO_GIT_PUSH.md`. Do not assume it is running.

## Documentation index (Phase 0)

- `docs/phase-0/PROJECT_SCOPE.md`
- `docs/phase-0/PROBLEM_PURPOSE_OBJECTIVES.md`
- `docs/phase-0/REQUIREMENTS.md`
- `docs/phase-0/ACTORS_AND_RBAC.md`
- `docs/phase-0/EVENT_CATALOG.md`
- `docs/phase-0/THREAT_CATALOG.md`
- `docs/phase-0/RISK_SCORING.md`
- `docs/phase-0/INCIDENT_WORKFLOW.md`
- `docs/phase-0/ARCHITECTURE.md`
- `docs/phase-0/API_CONTRACT_OVERVIEW.md`
- `docs/phase-0/DATABASE_ENTITIES.md`
- `docs/phase-0/DATASET_STRATEGY.md`
- `docs/phase-0/TEAM_ROLES.md`
- `docs/phase-0/DEMO_SCENARIO.md`
- `docs/phase-0/FUTURE_SCOPE.md`
- `docs/phase-0/PHASE_0_ACCEPTANCE_CHECKLIST.md`
