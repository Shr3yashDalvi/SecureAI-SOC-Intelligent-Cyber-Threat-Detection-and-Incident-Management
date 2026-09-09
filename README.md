# SecureAI SOC: Intelligent Cyber Threat Detection and Incident Management

**Current Development Status: Phase 7 — Behaviour + PRE-ML Risk (Phases 5–7 COMPLETE / TEST VALIDATED)**

SecureAI SOC is a final-year Information Technology project. It is a prototype security operations system that collects application security events from a demo company portal, analyses them with rules, machine learning, anomaly detection and user-behaviour analysis, calculates a risk score, and manages alerts and incidents.

Phases 0–4 are complete. Phases 5–7 add correlation, feature engineering, deterministic rules, behaviour scoring, and **PRE-ML** risk (rules + behaviour only). Random Forest, Isolation Forest, SHAP, alerts, and incidents are **not** implemented yet.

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

**Phases 5–7 — Events → Features → Rules → Behaviour → PRE-ML Risk**

Status: **COMPLETE / TEST VALIDATED**

Implemented: correlation windows, research feature snapshots, six deterministic threats, behaviour score, PRE-ML risk + floors, EMP-104 account-takeover and low-and-slow integration tests.

Not yet implemented: Random Forest, Isolation Forest, SHAP, full research risk formula, alerts, incidents, full SOC dashboard.

Infrastructure: Live PostgreSQL / Alembic remain **PENDING VERIFICATION** (local `secureai` credentials are not authenticating).

See `PROJECT_STATUS.md` and `docs/phase-0/` … `docs/phase-7/`.

## Local startup

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Set JWT_SECRET to a long random value
# Create PostgreSQL database/role first (see docs/phase-2/setup.md)
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### DEMO_MODE seed (optional)

```powershell
# In backend/.env set DEMO_MODE=true
$env:DEMO_EMP104_PASSWORD = "<local-only-password>"
$env:DEMO_ADMIN_PASSWORD = "<local-only-password>"
python -m app.scripts.seed_demo
# Or: python -m app.scripts.seed_demo --generate-passwords
```

- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health

### Frontend

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

- App: http://localhost:5173
- System status: http://localhost:5173/system-status

### Docker Compose (optional)

```powershell
docker compose up --build
```

## Version 1 scope

In scope: four roles (`EMPLOYEE`, `SECURITY_ANALYST`, `ADMIN`, `AUDITOR`), the frozen event and threat catalogues, prototype risk scoring, SOC alert/incident workflow, and later local Docker deployment.

Out of Version 1: network IDS product features, Kafka, Redis, threat-intelligence feeds, automatic retraining, multi-tenant SaaS, paid cloud, blockchain audit, investigation assistant, Spring Boot/Java. Details: `docs/phase-0/FUTURE_SCOPE.md`.

## High-level architecture

```text
React  →  FastAPI  →  Rules / ML / Behaviour / Risk  →  PostgreSQL  →  Alerts  →  Incidents
```

The React app talks only to FastAPI (REST and later WebSocket notifications). It never talks to PostgreSQL. FastAPI is the **only** application backend.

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
| **1** | Detailed requirements and system design |
| **2 (current)** | Project foundation and database setup |
| **3** | Authentication, JWT and RBAC |
| Later | Events, detection, ML, SOC UI, tests, Docker hardening |

## Repository structure

```text
├── .cursor/rules/
├── backend/           FastAPI foundation (Phase 2)
├── frontend/          React foundation (Phase 2)
├── ml/                Models and notebooks (later)
├── docs/phase-0/      Scope freeze
├── docs/phase-1/      Detailed design
├── docs/phase-2/      Foundation setup notes
├── scripts/
├── tests/
├── compose.yaml
├── .gitignore
├── README.md
└── PROJECT_STATUS.md
```

## Documentation index

- `docs/phase-2/setup.md`
- `docs/phase-2/backend-foundation.md`
- `docs/phase-2/frontend-foundation.md`
- `docs/phase-2/database-setup.md`
- `docs/phase-2/development-environment.md`
- `docs/phase-2/phase-2-checklist.md`
