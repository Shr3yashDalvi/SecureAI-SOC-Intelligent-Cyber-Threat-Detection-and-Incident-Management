# Backend

SecureAI SOC FastAPI application.

## Requirements

- Python 3.11+ (developed with Python 3.13)
- PostgreSQL 16 (local or Docker)

## Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` with your local PostgreSQL credentials. Never commit `.env`.

## Database

Create the database and role once (as a PostgreSQL superuser):

```sql
CREATE USER secureai WITH PASSWORD 'change_me';
CREATE DATABASE secureai_soc OWNER secureai;
```

Then apply migrations:

```powershell
cd backend
alembic upgrade head
python -c "from app.database.session import SessionLocal; from app.database.seed import seed_roles; db=SessionLocal(); print(seed_roles(db)); db.close()"
```

## Run API

```powershell
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- OpenAPI: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health
- Database health: http://localhost:8000/api/v1/health/database

## Tests

```powershell
cd backend
pytest
```

## Phase 2 boundary

This package currently provides foundation only:

- configuration
- SQLAlchemy models
- Alembic migrations
- health endpoints

It does **not** implement JWT authentication, RBAC enforcement, detection, ML, risk scoring, alerts, or incidents.
