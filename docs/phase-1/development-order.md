# Development Order

Implementation is a **single-developer codebase**. Academic presentation topics may follow the Phase 0 module map; Git history is not split by teammate.

Do not treat machine learning as a blocker. Ship the rule-based SOC path first.

---

## 1. Ordered work

```text
1. Project foundation
2. PostgreSQL connection
3. SQLAlchemy foundation
4. Alembic foundation
5. Authentication
6. JWT
7. Refresh sessions
8. RBAC
9. Demo company portal
10. Security event collection
11. Rule engine
12. Basic rule-based risk engine
13. Alerts
14. Incidents
15. Audit logs
16. Dataset preparation
17. Random Forest
18. Isolation Forest
19. ML integration
20. User behaviour analysis
21. Final combined risk engine
22. Dashboard
23. WebSocket alerts
24. Reports
25. Automated testing
26. Docker
27. Final documentation
28. Final demo validation
```

---

## 2. Critical path

First:

```text
Event → Rule → Risk → Alert → Incident
```

Using rules + a temporary risk function (rule score only, other weights renormalized or zeroed **only after** documenting `PARTIAL` completeness — never silent SAFE).

Then add:

```text
Random Forest
+ Isolation Forest
+ Behaviour analysis
```

Then combine with the prototype weights.

---

## 3. Phase mapping (later)

| When | Items |
| --- | --- |
| Phase 2 | Items 1–4 |
| Later implementation phases | Items 5–28 |

Phase 1 produces design only.

---

## 4. Official demo (unchanged)

```text
EMP-104
Normal: Pune, 9 AM–6 PM, known office laptop, 8 downloads/day

Attack:
18 failed logins
→ successful login at 3 AM
→ unknown device
→ new location
→ admin access attempt
→ 650 confidential downloads
```

Expected pipeline:

```text
Security events → rules → ML → anomaly → behaviour → risk
→ alert → incident → investigation → response → audit
```

Do not invent ML confidence before models are trained. Do not hard-code CRITICAL.
