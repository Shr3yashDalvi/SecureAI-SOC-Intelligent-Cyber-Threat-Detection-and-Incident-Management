# Error Handling

Clients receive a stable JSON envelope. Internal stack traces stay in server logs, never in API bodies.

```json
{
  "error": {
    "code": "ACCOUNT_LOCKED",
    "message": "The account is temporarily locked."
  }
}
```

Optional `details` array for field validation (no secrets):

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [
      { "field": "email", "issue": "invalid format" }
    ]
  }
}
```

---

## 1. HTTP statuses

| Status | When |
| --- | --- |
| 400 Bad Request | Malformed JSON that is not a schema problem |
| 401 Unauthorized | Missing/invalid/expired token, bad credentials |
| 403 Forbidden | Authenticated but not allowed |
| 404 Not Found | Unknown id |
| 409 Conflict | Duplicate email, illegal incident transition |
| 422 Validation Error | Pydantic/schema failures, unknown event_type |
| 429 Too Many Requests | Optional IP login flood control |
| 500 Internal Server Error | Unexpected failure; generic message |
| 503 Service Unavailable | Database unreachable |

Account lock uses **401** with `code: ACCOUNT_LOCKED` so the login form can show the specified message. Do not return 500 for expected auth failures.

---

## 2. Standard codes

| Code | Typical status |
| --- | --- |
| `INVALID_CREDENTIALS` | 401 |
| `ACCOUNT_LOCKED` | 401 |
| `ACCOUNT_DISABLED` | 403 |
| `INVALID_REFRESH_TOKEN` | 401 |
| `UNAUTHENTICATED` | 401 |
| `FORBIDDEN` | 403 |
| `NOT_FOUND` | 404 |
| `CONFLICT` | 409 |
| `INVALID_TRANSITION` | 409 |
| `VALIDATION_ERROR` | 422 |
| `RATE_LIMITED` | 429 |
| `INTERNAL_ERROR` | 500 |
| `DATABASE_UNAVAILABLE` | 503 |
| `DETECTOR_UNAVAILABLE` | 200 on the event path (partial processing) plus a warning notification |

---

## 3. Reliability behaviours

### Database failure

Return 503 `DATABASE_UNAVAILABLE`. Do not record a fake SAFE score.

### Malformed event

Return 422. Do not insert a scored event.

### Missing ML model

Do not fail the whole portal action if rules can run.

```text
Store event
    → run available rules
    → run behaviour checks
    → ML status = UNAVAILABLE
    → partial risk (renormalized weights)
    → system warning notification
```

The user-facing file download or login can still succeed. SOC sees `completeness = PARTIAL`.

### Unexpected processing failure

Log internally. Return 500 to the caller if the request cannot finish. If the event was already stored, set `processing_status = FAILED`. Never include traceback in JSON.
