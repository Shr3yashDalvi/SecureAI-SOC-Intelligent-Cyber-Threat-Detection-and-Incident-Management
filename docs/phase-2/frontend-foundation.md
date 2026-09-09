# Frontend Foundation (Phase 2)

## What was implemented

- React + TypeScript + Vite application
- Material UI theme shell
- React Router routes:
  - `/`
  - `/system-status`
- Central Axios client (`src/api/client.ts`) using `VITE_API_BASE_URL`
- System status page that calls:
  - `GET /health`
  - `GET /health/database`
- Vitest + React Testing Library smoke test for the home page

## Not implemented (later phases)

- Login UI
- SOC dashboard
- Events / alerts / incidents screens
- JWT interceptors
- Charts / reports
