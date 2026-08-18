# Requires PowerShell 5+
# Starts the SecureAI SOC automatic Git backup watcher.
# This does not enable itself. Run it only when you want auto-push.

$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "auto_git_push.ps1"

Write-Host "SecureAI SOC: starting auto Git push watcher"
Write-Host "Script: $script"
Write-Host "Commits are debounced (~5 seconds after the last save), not per keystroke."
Write-Host "Stop with Ctrl+C."
Write-Host ""

& powershell -NoProfile -ExecutionPolicy Bypass -File $script
exit $LASTEXITCODE
