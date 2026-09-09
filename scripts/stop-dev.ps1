# Requires PowerShell 5+
# Stops common local SecureAI SOC development listeners on ports 8000 and 5173.

$ErrorActionPreference = "SilentlyContinue"

function Stop-Port {
  param([int]$Port)
  $connections = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
  foreach ($conn in $connections) {
    Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue
    Write-Host "Stopped process $($conn.OwningProcess) on port $Port"
  }
}

Stop-Port -Port 8000
Stop-Port -Port 5173
Write-Host "Done."
