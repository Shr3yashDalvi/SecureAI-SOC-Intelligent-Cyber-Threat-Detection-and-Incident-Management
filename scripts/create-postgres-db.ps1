# Create local PostgreSQL role and database for SecureAI SOC Phase 2.
# Usage (PowerShell), as a PostgreSQL superuser:
#   $env:PGPASSWORD = "<postgres-superuser-password>"
#   powershell -File scripts/create-postgres-db.ps1

$ErrorActionPreference = "Stop"
$env:Path = "C:\Program Files\PostgreSQL\16\bin;" + $env:Path

$dbName = if ($env:DATABASE_NAME) { $env:DATABASE_NAME } else { "secureai_soc" }
$dbUser = if ($env:DATABASE_USER) { $env:DATABASE_USER } else { "secureai" }
$dbPassword = if ($env:DATABASE_PASSWORD) { $env:DATABASE_PASSWORD } else { "change_me" }
$superUser = if ($env:PGUSER) { $env:PGUSER } else { "postgres" }

Write-Host "Creating role/database as $superUser ..."

$sql = @"
DO `$`$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '$dbUser') THEN
    CREATE ROLE $dbUser LOGIN PASSWORD '$dbPassword';
  END IF;
END
`$`$;
SELECT 'CREATE DATABASE $dbName OWNER $dbUser'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$dbName')\gexec
GRANT ALL PRIVILEGES ON DATABASE $dbName TO $dbUser;
"@

$sql | psql -U $superUser -h localhost -d postgres
Write-Host "Done. Update backend/.env if needed, then run: alembic upgrade head"
