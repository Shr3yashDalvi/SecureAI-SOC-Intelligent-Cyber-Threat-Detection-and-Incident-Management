# Configuration

Values below are prototype defaults. Secrets are never committed.

Create a local `.env` in Phase 2 from these **names**. Do not paste production secrets into Git.

---

## 1. Environment variable names

```text
APP_ENV=local
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/secureai_soc
JWT_SECRET=<set-in-environment>
JWT_ISSUER=secureai-soc

ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

ACCOUNT_LOCK_THRESHOLD=5
ACCOUNT_LOCK_DURATION_MINUTES=15

BRUTE_FORCE_THRESHOLD=10
BRUTE_FORCE_WINDOW_MINUTES=5

MASS_DOWNLOAD_THRESHOLD=100
MASS_DOWNLOAD_WINDOW_MINUTES=10

WORKING_HOUR_START=09:00
WORKING_HOUR_END=18:00

RISK_WEIGHT_ML=0.35
RISK_WEIGHT_ANOMALY=0.25
RISK_WEIGHT_RULES=0.25
RISK_WEIGHT_BEHAVIOUR=0.15

MEDIUM_THRESHOLD=51
HIGH_THRESHOLD=76
CRITICAL_THRESHOLD=91

ML_RF_ARTIFACT_PATH=
ML_IF_ARTIFACT_PATH=
```

Empty ML paths mean models are `UNAVAILABLE` (partial risk policy).

Frontend (later):

```text
VITE_API_BASE_URL=http://localhost:8000
```

---

## 2. What is not configured here

- Kafka, Redis, cloud keys, threat-intel APIs.
- Real JWT secrets, database passwords, or API keys in documentation.

Rule thresholds may also be edited by `ADMIN` in `detection_rules.threshold_json`; environment values are the defaults at bootstrap.
