# Phase 2 Setup

Phase 2 builds the project foundation: FastAPI, React, PostgreSQL wiring, Alembic, health checks and local Docker Compose files.

## Prerequisites

- Python 3.11+ (validated with 3.13)
- Node.js 20+
- PostgreSQL 16
- Docker Desktop optional (Compose files included; Docker was not available in one development environment)

## Quick start (without Docker)

### 1. PostgreSQL

As a PostgreSQL superuser, create the role and database:

```sql
CREATE USER secureai WITH PASSWORD 'change_me';
CREATE DATABASE secureai_soc OWNER secureai;
```

Or:

```powershell
$env:PGPASSWORD = "<your-postgres-superuser-password>"
powershell -ExecutionPolicy Bypass -File scripts/create-postgres-db.ps1
```

### 2. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
python -c "from app.database.session import SessionLocal; from app.database.seed import seed_roles; db=SessionLocal(); print('roles_created', seed_roles(db)); db.close()"
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open http://localhost:5173/system-status

### 4. Optional helper

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start-dev.ps1
```

## Docker Compose

```powershell
copy .env.example .env
copy backend\.env.example backend\.env
docker compose up --build
```

Then:

- API docs: http://localhost:8000/docs
- Frontend: http://localhost:5173
- Health: http://localhost:8000/api/v1/health

## Tests

```powershell
cd backend
.\.venv\Scripts\pytest.exe

cd ..\frontend
npm test
```
