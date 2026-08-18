# Authentication Design

Version 1 uses FastAPI, Argon2, JWT access tokens and hashed refresh sessions in PostgreSQL.

There is no public registration. `ADMIN` creates accounts.

---

## 1. User record (conceptual)

| Field | Notes |
| --- | --- |
| `id` | Integer primary key (demo user `104` is EMP-104) |
| `employee_code` | Unique display code, for example `EMP-104` |
| `name` | Display name |
| `email` | Unique login identifier, stored lowercase |
| `password_hash` | Argon2 hash only |
| `role` | Derived from `user_roles` (exactly one Version 1 role) |
| `is_active` | Disabled accounts cannot authenticate |
| `is_locked` | Authentication lock or admin lock |
| `locked_until` | Null if unlocked; set for temporary auth locks |
| `failed_login_count` | Consecutive password failures; reset on success |
| `created_at` | Timestamp |
| `updated_at` | Timestamp |

`role` in API responses is not a client-supplied grant. The server loads it from `user_roles`.

---

## 2. Password storage

```text
Plain password
    → Argon2 hash
    → password_hash
    → PostgreSQL
```

- Never log the password, the hash comparison inputs, or JWT secrets.
- Verify with the same Argon2 parameters used at hash time.
- Password change requires the current password, then stores a new hash.

---

## 3. Login

```text
Email + password
    → find user by email
    → if missing: LOGIN_FAILED (no user enumeration message)
    → verify password
    → if invalid: increment failed_login_count; maybe auth-lock; LOGIN_FAILED
    → if inactive: 403 ACCOUNT_DISABLED
    → if locked / locked_until in the future: 401 ACCOUNT_LOCKED (see error-handling.md)
    → create user_sessions row
    → issue access JWT
    → issue refresh token (store hash only)
    → reset failed_login_count
    → LOGIN_SUCCESS
    → DEVICE_SEEN
    → enrichment events when applicable
```

Success response (conceptual):

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 1800,
  "refresh_token": "<opaque-refresh-token>",
  "user": {
    "id": 104,
    "employee_code": "EMP-104",
    "name": "Employee 104",
    "email": "emp104@demo.local",
    "role": "EMPLOYEE"
  }
}
```

Invalid credentials always use a generic message plus `LOGIN_FAILED` when a target user can be associated; unknown emails still return the same public message.

HTTP: `401` with `INVALID_CREDENTIALS`.

---

## 4. JWT access token

Proposed claims:

| Claim | Meaning |
| --- | --- |
| `sub` | User id as string |
| `role` | `EMPLOYEE` / `SECURITY_ANALYST` / `ADMIN` / `AUDITOR` |
| `sid` | Session id |
| `iat` | Issued at |
| `exp` | Expiry |
| `iss` | `secureai-soc` |

- Algorithm: HS256 with `JWT_SECRET` from the environment (Phase 2 may choose RS256; Version 1 local prototype may use HS256).
- Default lifetime: **30 minutes** (`ACCESS_TOKEN_EXPIRE_MINUTES=30`).
- Sent as `Authorization: Bearer <access_token>`.
- Access tokens are not stored in the database. Revocation is session-based: if `sid` is revoked, access tokens with that `sid` are rejected even if not yet expired.

---

## 5. Refresh token

- Default lifetime: **7 days** (`REFRESH_TOKEN_EXPIRE_DAYS=7`).
- Opaque random token returned once to the client.
- Only a hash is stored on `user_sessions`.
- `POST /api/v1/auth/refresh` rotates the refresh token: old hash is invalidated, new token issued.
- Reuse of a revoked refresh token fails with 401 and revokes that session family.

---

## 6. Logout and session revocation

| Action | Behaviour |
| --- | --- |
| Logout current | Revoke the session identified by the refresh token / `sid` |
| Logout all devices | Revoke every `user_sessions` row for that user |
| Admin revoke | Approved/simulated `REVOKE_SESSIONS` response action |
| Password change | Revoke all other sessions for that user |

---

## 7. Account locking — two different mechanisms

These are not the same control.

### 7.1 Authentication protection (login path)

```text
5 consecutive incorrect passwords for the same existing account
    → is_locked = true
    → locked_until = now + ACCOUNT_LOCK_DURATION_MINUTES
    → ACCOUNT_LOCKED event
```

- Default threshold: `ACCOUNT_LOCK_THRESHOLD=5`.
- Default duration: `ACCOUNT_LOCK_DURATION_MINUTES=15`.
- Successful login resets `failed_login_count`.
- Purpose: stop password spraying on the login endpoint.
- `ADMIN` can unlock early.

### 7.2 SOC brute-force detection (risk path)

```text
More than 10 LOGIN_FAILED events for the same user_id or source_ip
within 5 minutes
    → RULE-AUTH-001
    → threat BRUTE_FORCE
    → rule score contribution
    → combined risk may create an alert/incident
```

SOC detection **recommends** `LOCK_ACCOUNT`. It does **not** lock the account solely because Random Forest produced a high score.

A demo with 18 failures will typically trip both: auth lock after five consecutive failures, and `BRUTE_FORCE` after ten failures in the window.

---

## 8. Admin lock vs temporary auth lock

| Source | `is_locked` | Unlock |
| --- | --- | --- |
| Consecutive password failures | Temporary until `locked_until` or admin unlock | Auto expiry or `ADMIN` |
| Admin lock / approved response | Until `ADMIN` unlocks | `ADMIN` only |
| ML high score alone | Must not lock | Not applicable |

---

## 9. Token usage in React

- React stores tokens only for API calls (memory plus a carefully chosen persistence strategy in implementation).
- React never reads PostgreSQL.
- Role in the JWT is a convenience claim; FastAPI reloads role from the database for authorisation decisions.

---

## 10. Configurable values

```text
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ACCOUNT_LOCK_THRESHOLD=5
ACCOUNT_LOCK_DURATION_MINUTES=15
```

No real secrets belong in this file. `JWT_SECRET` is an environment variable only.
