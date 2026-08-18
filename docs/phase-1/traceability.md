# Requirement Traceability

Maps major Phase 1 requirements to module, API, data store and test.

| Requirement | Module | API | Database entity | Test case |
| --- | --- | --- | --- | --- |
| FR-AUTH-001 | Authentication | POST /api/v1/users | users | TC-AUTH-010 |
| FR-AUTH-002 | Authentication | POST /api/v1/auth/login | users, user_sessions | TC-AUTH-001 |
| FR-AUTH-003 | Authentication | POST /api/v1/auth/logout | user_sessions | TC-AUTH-003 |
| FR-AUTH-004 | Authentication | POST /api/v1/auth/login | user_sessions | TC-AUTH-004 |
| FR-AUTH-005 | Authentication | POST /api/v1/auth/refresh | user_sessions | TC-AUTH-004 |
| FR-AUTH-006 | Authentication | GET any + refresh | user_sessions | TC-AUTH-004 |
| FR-AUTH-007 | Authentication | POST /api/v1/auth/change-password | users, user_sessions | TC-AUTH-007 |
| FR-AUTH-008 | Authentication | POST /api/v1/auth/login | users | TC-AUTH-008 |
| FR-AUTH-009 | Authentication | POST /api/v1/users/{id}/lock | users | TC-AUTH-009 |
| FR-AUTH-010 | Authentication | POST /api/v1/auth/logout-all | user_sessions | TC-AUTH-003 |
| FR-AUTH-011 | Authentication | POST /api/v1/users | users.password_hash | TC-AUTH-011 |
| FR-AUTH-012 | Authentication | POST /api/v1/auth/login | users.is_locked | TC-AUTH-008 |
| FR-AUTH-013 | Events | login | security_events, login_history | TC-AUTH-001, TC-AUTH-002 |
| FR-RBAC-001 | Access control | user_roles | roles, user_roles | TC-RBAC-001 |
| FR-RBAC-002 | Access control | POST/PATCH users | user_roles | TC-RBAC-001 |
| FR-RBAC-003 | Access control | all protected routes | user_sessions | TC-RBAC-002 |
| FR-RBAC-004 | Access control | matrix routes | user_roles | TC-RBAC-003 |
| FR-RBAC-005 | Access control | FastAPI dependencies | user_roles | TC-RBAC-002 |
| FR-RBAC-006 | Events / rules | GET /api/v1/users | security_events | TC-RBAC-004 |
| FR-EVT-001 | Event model | GET/POST events | security_events | TC-EVT-001 |
| FR-EVT-002 | Event model | event pipeline | security_events | TC-EVT-001 |
| FR-EVT-003 | Portal | files + auth | security_events, file_access_events | TC-EVT-002 |
| FR-EVT-004 | Event pipeline | POST /api/v1/events | none on failure | TC-EVT-003 |
| FR-EVT-005 | Events | GET /api/v1/events, /events/me | security_events | TC-EVT-004 |
| FR-EVT-006 | Events | POST /api/v1/events | security_events | TC-EVT-005 |
| FR-DET-001 | Detection | pipeline | rule_results | TC-RULE-001 |
| FR-DET-002 | Rule engine | GET/PATCH /api/v1/rules | detection_rules | TC-RULE-001 |
| FR-DET-003 | Behaviour | pipeline | behaviour_profiles | TC-RULE-006 |
| FR-DET-004 | ML | pipeline | ml_predictions | TC-RISK-002 |
| FR-DET-005 | ML | pipeline | anomaly_results | TC-RISK-002 |
| FR-DET-006 | Risk | pipeline | risk_assessments, notifications | TC-RISK-003 |
| FR-DET-007 | Incidents | GET incident | ml_predictions | TC-INC-003 |
| FR-RISK-001 | Risk engine | pipeline | risk_assessments | TC-RISK-001 |
| FR-RISK-002 | Risk engine | pipeline | risk_assessments | TC-RISK-001 |
| FR-RISK-003 | Risk engine | pipeline | risk_assessments | TC-RISK-001 |
| FR-RISK-004 | Risk engine | pipeline | risk_assessments | TC-RISK-001 |
| FR-RISK-005 | Risk engine | pipeline | risk_assessments | TC-RISK-003 |
| FR-ALT-001 | Alerts | pipeline | alerts | TC-ALT-001 |
| FR-ALT-002 | Alerts | GET /api/v1/alerts | alerts | TC-ALT-002 |
| FR-ALT-003 | Alerts | PATCH /api/v1/alerts/{id} | alerts | TC-ALT-002 |
| FR-ALT-004 | Alerts | PATCH /api/v1/alerts/{id} | alerts | TC-ALT-002 |
| FR-ALT-005 | Alerts | PATCH escalate | alerts, incidents | TC-ALT-003 |
| FR-INC-001 | Incidents | POST status | incidents | TC-INC-001 |
| FR-INC-002 | Incidents | assign/notes/resolve | incident_notes | TC-INC-002 |
| FR-INC-003 | Incidents | GET /api/v1/incidents/{id} | risk_assessments, rule_results | TC-INC-003 |
| FR-INC-004 | Incidents | POST actions | incident_actions | TC-INC-004 |
| FR-INC-005 | Incidents | GET incidents | incidents | TC-INC-005 |
| FR-AUD-001 | Audit | side effects | audit_logs | TC-AUD-001 |
| FR-AUD-002 | Audit | GET /api/v1/audit | audit_logs | TC-AUD-001 |
| FR-AUD-003 | Audit | GET /api/v1/audit | audit_logs | TC-AUD-002 |
| FR-DASH-001 | Dashboard | GET /dashboard/summary | security_events, alerts, incidents | TC-DASH-001 |
| FR-DASH-002 | Dashboard | chart endpoints | aggregates | TC-DASH-001 |
| FR-DASH-003 | Dashboard | model-monitoring | model_metrics | TC-DASH-002 |
| FR-REP-001 | Reports | GET /api/v1/reports/* | incidents, alerts | TC-REP-001 |
| FR-PORTAL-001 | Files | GET files/download | company_files, file_access_events | TC-EVT-002 |
| FR-PORTAL-002 | Files | POST /api/v1/files | company_files | TC-RULE-005 |
| NFR-SEC-001 | Security | all | users.password_hash | TC-AUTH-011 |
| NFR-REL-001 | Reliability | all | — | covered with 503 contract in error-handling.md |
| NFR-REL-003 | Reliability | pipeline | ml_predictions.status | TC-RISK-003 |
