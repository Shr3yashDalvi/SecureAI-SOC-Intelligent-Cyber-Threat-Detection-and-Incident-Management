# Requires PowerShell 5+
# Starts local backend and frontend for Phase 2 foundation work.
# PostgreSQL must already be running and migrated.

$ErrorActionPreference = "Stop"
$Root = Resolve-Path (Join-Path $PSScriptRoot "..")

Write-Host "SecureAI SOC development start"
Write-Host "Root: $Root"
Write-Host "Start PostgreSQL separately if it is not already running."
Write-Host "Backend: http://localhost:8000/docs"
Write-Host "Frontend: http://localhost:5173"
Write-Host ""

Start-Process powershell -ArgumentList @(
  "-NoExit",
  "-Command",
  "cd `"$Root\backend`"; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
)

Start-Process powershell -ArgumentList @(
  "-NoExit",
  "-Command",
  "cd `"$Root\frontend`"; npm run dev"
)
