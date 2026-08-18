# Team Roles and Ownership

**Phase:** 0 — academic topic map for a four-member team.

**Implementation:** the repository is a single-developer codebase. The matrix below is for reviews and presentations. It does not mean separate implementations or handoff documents.

Every member must understand the overall architecture in `ARCHITECTURE.md`, even outside their primary track.

---

## 1. Ownership matrix

| Area | Shreyash | Avdhoot | Arya | Ananya |
| --- | --- | --- | --- | --- |
| Dataset research, preprocessing, EDA | **Owns** |  | Integrates inference | Consumes explanations in UI |
| Feature engineering, RF, Isolation Forest, SHAP | **Owns** |  |  |  |
| Model evaluation and artifacts | **Owns** |  |  |  |
| ML risk outputs (score/class/version, normalized anomaly) | **Owns** |  | Wires into risk engine | Displays |
| Authentication, Argon2, JWT, refresh strategy |  | **Owns** | App structure support | Auth UI / token storage |
| RBAC, account lock/unlock APIs |  | **Owns** |  | Admin/employee UI |
| Security rule engine |  | **Owns** | Event pipeline calls rules | Displays triggered rules |
| API-security requirements, security audit logic |  | **Owns** |  |  |
| FastAPI app architecture |  |  | **Owns** |  |
| SQLAlchemy, PostgreSQL, Alembic |  |  | **Owns** |  |
| Event pipeline, risk engine |  | Rules input | **Owns** |  |
| Alerts, incidents, dashboard APIs, reports |  |  | **Owns** | SOC UI |
| WebSockets |  |  | **Owns** server | **Owns** client |
| Integration testing (API) |  | Security cases | **Owns** |  |
| React + TypeScript app |  |  |  | **Owns** |
| Employee portal, SOC dashboard, charts, reports |  |  |  | **Owns** |
| REST integration |  |  | API contracts | **Owns** client |

---

## 2. Shreyash — ML / data

Owns:

- dataset research;
- preprocessing;
- EDA;
- feature engineering;
- Random Forest;
- Isolation Forest;
- SHAP;
- model evaluation;
- model artifacts;
- ML risk outputs.

Does not invent accuracy. Does not auto-enforce account locks from model scores.

---

## 3. Avdhoot — backend security

Owns:

- authentication;
- password hashing;
- JWT;
- access/refresh token strategy;
- RBAC;
- account locking;
- security-rule engine;
- API-security requirements;
- security-related audit logic.

Locks require Admin (or approved/simulated) policy, not ML-only automation.

---

## 4. Arya — core backend

Owns:

- FastAPI application architecture;
- SQLAlchemy;
- PostgreSQL;
- Alembic;
- event pipeline;
- risk engine;
- alerts;
- incidents;
- WebSockets;
- dashboard APIs;
- reports;
- integration testing.

There is no second backend language/framework.

---

## 5. Ananya — frontend

Owns:

- React/TypeScript application;
- authentication UI;
- employee portal;
- SOC dashboard;
- events view;
- alerts view;
- incident management UI;
- audit view;
- charts;
- reports;
- REST integration;
- WebSocket client.

Business logic and authorisation stay on the server. The UI must not talk to PostgreSQL.

---

## 6. Shared duties

- Follow Cursor project rules in `.cursor/rules/`.
- Read `PROJECT_STATUS.md` before starting work; do not implement a later phase early.
- Keep Version 1 scope and future scope separated.
- Do not commit `.env`, secrets, or raw private datasets.
- Coordinate interfaces (event schema, risk DTO, alert/incident JSON) before coding in Phase 1+.
