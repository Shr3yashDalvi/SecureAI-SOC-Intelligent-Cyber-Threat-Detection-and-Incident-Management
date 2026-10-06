# Security Hardening

Phase 11 did not redesign authentication. The following were checked and tightened where needed.

## Secrets

- `.env` remains gitignored
- `.env.example` uses placeholders only
- JWT secret is required to be ≥ 32 characters and is not committed
- Database password is not committed
- Native PostgreSQL init password files (`.init-pwfile`, `.super-pwfile`, `.pwfile`) are gitignored and live outside the repository under `%LOCALAPPDATA%\SecureAI-SOC\`
- API error bodies do not include `DATABASE_URL`, passwords, JWT secrets, or stack traces

## Sessions and database

- One SQLAlchemy engine with `pool_pre_ping`, pool size 5, max overflow 10, recycle 1800s
- `get_db` rolls back on exception and always closes the session
- Detection pipeline (`process_security_event`) commits risk/alert/incident together and rolls back on failure
- Password hashing remains Argon2

## HTTP status

| Status | Use |
| --- | --- |
| 401 | Unauthenticated, invalid credentials, locked account, invalid refresh |
| 403 | Authenticated but forbidden |
| 409 | Illegal incident transition / conflict |
| 422 | Pydantic validation |
| 503 | Database unavailable (`OperationalError`) |

## CORS

Development allows the configured `FRONTEND_ORIGIN` (default `http://localhost:5173`) with credentials. `allow_origins=["*"]` is not used. Production must set an explicit frontend origin.

## JWT

Expiry, refresh-session validation, logout/revoke, and account lock remain as implemented in Phase 3.
