# Development Environment (Phase 2)

## Local processes

| Service | Default |
| --- | --- |
| PostgreSQL | `localhost:5432` |
| FastAPI | `http://localhost:8000` |
| React Vite | `http://localhost:5173` |

## Environment files

- `backend/.env.example` → copy to `backend/.env`
- `frontend/.env.example` → copy to `frontend/.env`
- root `.env.example` for Compose samples

Real `.env` files are gitignored.

## Docker Compose

File: `compose.yaml`

Services: `postgres`, `backend`, `frontend`

Volume: `postgres_data`

If Docker Desktop is not installed, use the local process workflow in `setup.md`.

## Scripts

- `scripts/start-dev.ps1` — opens backend and frontend terminals
- `scripts/stop-dev.ps1` — stops listeners on ports 8000 and 5173
- `scripts/create-postgres-db.ps1` — creates role/database as superuser
- `scripts/auto_git_push.ps1` — optional Phase 0 watcher (keep off during large Agent batches)
