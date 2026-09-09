# Phase 3 Checklist

## Authentication

- [x] Argon2 password hashing
- [x] Login / logout / logout-all / refresh / change-password / me
- [x] JWT access tokens (30m default)
- [x] Hashed refresh sessions (7d default)
- [x] Session revocation
- [x] Auth account lock threshold
- [x] Admin user create / lock / unlock
- [x] RBAC dependencies
- [x] ADMIN probe returns 403 for EMPLOYEE + `ADMIN_ACCESS_ATTEMPT`
- [x] Auth security events + correlation metadata
- [x] Device / location / off-hours context events
- [x] DEMO_MODE seed script (no committed passwords)
- [x] Demo timestamp interface documented
- [x] Backend auth tests

## Explicitly not in Phase 3

- [ ] Detection engine / rules scoring
- [ ] Random Forest / Isolation Forest / SHAP
- [ ] Final risk engine
- [ ] Alerts / incidents
- [ ] Mass-download detection
- [ ] Full SOC dashboard
- [ ] DEMO_MODE event injector implementation
