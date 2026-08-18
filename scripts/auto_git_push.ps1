# Requires PowerShell 5+
# Watches the repository for saved file changes, debounces, then commits and pushes.
# Does not force-push. Does not rewrite history.

$ErrorActionPreference = "Stop"

$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $RepoRoot

$DebounceMs = 5000
$mutexKey = ($RepoRoot.Path.ToLower() -replace "[^a-z0-9]", "")
if ($mutexKey.Length -gt 40) {
  $mutexKey = $mutexKey.Substring(0, 40)
}
$MutexName = "Local\\SecureAI-SOC-AutoGitPush-" + $mutexKey

$IgnoredDirNames = @(
  ".git",
  ".venv",
  "venv",
  "node_modules",
  "dist",
  "build",
  "__pycache__",
  ".pytest_cache",
  ".mypy_cache",
  ".ruff_cache",
  "coverage",
  ".ipynb_checkpoints",
  "htmlcov"
)

function Write-Log {
  param([string]$Message)
  $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
  Write-Host "[$ts] $Message"
}

function Test-IgnoredRelativePath {
  param([string]$RelativePath)
  if ([string]::IsNullOrWhiteSpace($RelativePath)) {
    return $true
  }
  $parts = @($RelativePath -replace "/", "\" -split "\\")
  foreach ($part in $parts) {
    if ($IgnoredDirNames -contains $part) {
      return $true
    }
  }
  return $false
}

function Test-ForbiddenRelativePath {
  param([string]$RelativePath)
  $n = ($RelativePath -replace "\\", "/").Trim()
  if ($n -eq ".env") { return $true }
  if ($n -like ".env.*" -and $n -ne ".env.example") { return $true }
  if ($n -match "\.(pem|key|p12|pfx)$") { return $true }
  if ($n -match "(^|/)(id_rsa|id_dsa|id_ecdsa|id_ed25519)$") { return $true }
  if ($n -match "(^|/)credentials\.json$") { return $true }
  if ($n -match "(^|/)secrets?\.json$") { return $true }
  return $false
}

function Get-RepoRelativePath {
  param([string]$FullPath)
  if ([string]::IsNullOrWhiteSpace($FullPath)) {
    return ""
  }
  $full = [System.IO.Path]::GetFullPath($FullPath)
  $root = [System.IO.Path]::GetFullPath($RepoRoot.Path)
  if (-not $full.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) {
    return $full
  }
  return $full.Substring($root.Length).TrimStart("\", "/")
}

function Invoke-SafetyUnstage {
  $staged = @(git diff --cached --name-only)
  $removed = @()
  foreach ($file in $staged) {
    if (Test-ForbiddenRelativePath $file) {
      git restore --staged -- $file 2>$null
      if ($LASTEXITCODE -ne 0) {
        git reset HEAD -- $file 2>$null
      }
      $removed += $file
    }
  }
  if ($removed.Count -gt 0) {
    Write-Log "Unstaged forbidden files: $($removed -join ', ')"
  }
}

function Invoke-AutoGit {
  $mutex = New-Object System.Threading.Mutex($false, $MutexName)
  $acquired = $false
  try {
    $acquired = $mutex.WaitOne(0)
    if (-not $acquired) {
      Write-Log "Skipped: another Git operation is already running."
      return $false
    }

    if (-not (Test-Path (Join-Path $RepoRoot.Path ".git"))) {
      Write-Log "ERROR: not a Git repository."
      return $true
    }

    if (Test-Path (Join-Path $RepoRoot.Path ".git/MERGE_HEAD")) {
      Write-Log "Skipped: merge in progress. Resolve it before auto-push."
      return $true
    }

    $porcelain = git status --porcelain
    if ([string]::IsNullOrWhiteSpace($porcelain)) {
      return $true
    }

    Write-Log "Detected changes. Running safety checks..."

    git add -A
    if ($LASTEXITCODE -ne 0) {
      Write-Log "ERROR: git add failed. Local files were not committed."
      return $true
    }

    Invoke-SafetyUnstage

    $stagedNow = @(git diff --cached --name-only)
    if ($stagedNow.Count -eq 0) {
      Write-Log "Nothing safe to commit after safety checks."
      return $true
    }

    $stamp = Get-Date -Format "yyyy-MM-dd HH-mm-ss"
    $message = "chore(auto): save $stamp"
    git commit -m $message
    if ($LASTEXITCODE -ne 0) {
      Write-Log "ERROR: git commit failed. No push attempted. Check Git user.name/user.email or hooks."
      return $true
    }

    $sha = (git rev-parse --short HEAD).Trim()
    $branch = (git branch --show-current).Trim()
    Write-Log "Committed $sha on $branch : $message"

    git push origin HEAD
    if ($LASTEXITCODE -ne 0) {
      Write-Log "ERROR: git push failed. The local commit $sha was preserved."
      Write-Log "Do not force-push. Pull/rebase (or otherwise reconcile) with origin, then push normally."
      return $true
    }

    Write-Log "Push succeeded for $branch ($sha)."
    return $true
  }
  catch {
    Write-Log "ERROR: $($_.Exception.Message)"
    return $true
  }
  finally {
    if ($acquired) {
      $mutex.ReleaseMutex() | Out-Null
    }
    $mutex.Dispose()
  }
}

if (-not (Test-Path (Join-Path $RepoRoot.Path ".git"))) {
  Write-Log "ERROR: $RepoRoot is not a Git repository."
  exit 1
}

Write-Host ""
Write-Host "SecureAI SOC — automatic Git backup watcher"
Write-Host "Repository: $($RepoRoot.Path)"
Write-Host "Debounce:  $DebounceMs ms after the last file change"
Write-Host ""
Write-Host "WARNING: Commits happen on saved/stable file changes, NOT after every keystroke."
Write-Host "Press Ctrl+C to stop."
Write-Host ""

$watcher = New-Object System.IO.FileSystemWatcher
$watcher.Path = $RepoRoot.Path
$watcher.IncludeSubdirectories = $true
$watcher.NotifyFilter = [System.IO.NotifyFilters]::FileName -bor
  [System.IO.NotifyFilters]::DirectoryName -bor
  [System.IO.NotifyFilters]::LastWrite
$watcher.InternalBufferSize = 65536
$watcher.EnableRaisingEvents = $false

$pending = $false

try {
  while ($true) {
    $result = $watcher.WaitForChanged([System.IO.WatcherChangeTypes]::All, $DebounceMs)
    if ($result.TimedOut) {
      if ($pending) {
        $ok = Invoke-AutoGit
        if ($ok) {
          $pending = $false
        }
      }
      continue
    }

    $candidates = @($result.Name, $result.OldName)
    $relevant = $false
    foreach ($name in $candidates) {
      if (-not [string]::IsNullOrWhiteSpace($name) -and -not (Test-IgnoredRelativePath $name)) {
        $relevant = $true
      }
    }
    if ($relevant) {
      $pending = $true
    }
  }
}
finally {
  $watcher.Dispose()
  Write-Log "Watcher stopped."
}
