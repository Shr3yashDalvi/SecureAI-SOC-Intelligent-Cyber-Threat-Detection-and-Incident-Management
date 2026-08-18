# Phase 0 Acceptance Checklist

Phase 0 is complete when the items below are true. **No application implementation is required.**

## Repository

- [x] Repository connection verified (`origin` points at the SecureAI SOC GitHub remote)
- [x] Current / default branch identified (`main`)
- [x] Existing useful content preserved (original README title expanded, not discarded)
- [x] `.gitignore` reviewed and present
- [x] Git workflow documented (Cursor rule + auto-push docs)
- [x] Auto-push watcher created (manual start only)
- [x] `PROJECT_STATUS.md` created
- [x] README updated and marked Phase 0

## Scope freeze

- [x] Technology stack frozen (FastAPI backend only; no Spring Boot / Java)
- [x] Version 1 scope frozen
- [x] Out-of-scope / future-scope list documented
- [x] User roles frozen (four roles + RBAC matrix)
- [x] Event catalogue frozen
- [x] Threat catalogue frozen (six primary threats)
- [x] Rule examples documented
- [x] Detection approaches documented (RF, Isolation Forest, rules, behaviour)
- [x] Risk formula documented as **configurable prototype weights**
- [x] Alert / incident policy documented
- [x] Incident workflow frozen
- [x] Response-action policy frozen (no ML-only automatic destructive actions)
- [x] High-level database entities documented (no migrations)
- [x] High-level API areas documented (no routes implemented)
- [x] Dataset strategy documented (no invented accuracy)
- [x] Main demo scenario documented
- [x] Team responsibilities documented
- [x] Architecture diagram created (including conceptual WebSockets)

## Quality gates

- [x] Isolation Forest described as **not** a native attack probability
- [x] Version 1 not mixed into future-scope implementation
- [x] No application FastAPI/React/SQL/ML/Docker/WebSocket implementation in Phase 0
- [x] Cursor project rules created under `.cursor/rules/`

Unchecked boxes should be treated as Phase 0 blockers. Implementation of the product is **Phase 1+**.
