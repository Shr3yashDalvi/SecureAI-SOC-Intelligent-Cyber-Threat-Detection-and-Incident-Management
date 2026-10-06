"""Provision a native local PostgreSQL 16 cluster for Phase 11.

The Windows PostgreSQL service on port 5432 is used when the application
role can authenticate. If that password does not match backend/.env, this
script creates a user-space data directory (outside the git repo) on port
5433 using the already-installed PostgreSQL 16 binaries. Docker is not used.

Passwords are never printed.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote_plus

PG_BIN = Path(r"C:\Program Files\PostgreSQL\16\bin")
DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "SecureAI-SOC" / "pg16"
APP_PORT_PREFERRED = 5432
APP_PORT_FALLBACK = 5433
BACKEND_ROOT = Path(__file__).resolve().parents[1] / "backend"


def _load_env() -> dict[str, str]:
    values: dict[str, str] = {}
    env_path = BACKEND_ROOT / ".env"
    if not env_path.exists():
        raise SystemExit("backend/.env is missing. Copy backend/.env.example first.")
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key] = value
    return values


def _psql_env(password: str) -> dict[str, str]:
    env = os.environ.copy()
    env["PGPASSWORD"] = password
    env["Path"] = str(PG_BIN) + os.pathsep + env.get("Path", "")
    return env


def _try_connect(user: str, password: str, host: str, port: int, database: str) -> bool:
    from sqlalchemy import create_engine, text

    uri = (
        f"postgresql+psycopg://{quote_plus(user)}:{quote_plus(password)}"
        f"@{host}:{port}/{database}"
    )
    engine = create_engine(uri, pool_pre_ping=True)
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False
    finally:
        engine.dispose()


def _run(args: list[str], *, env: dict[str, str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        env=env,
        check=check,
        text=True,
        capture_output=True,
    )


def _write_port(port: int, values: dict[str, str]) -> None:
    env_path = BACKEND_ROOT / ".env"
    lines = env_path.read_text(encoding="utf-8").splitlines()
    updated = False
    out: list[str] = []
    for line in lines:
        if line.startswith("DATABASE_PORT="):
            out.append(f"DATABASE_PORT={port}")
            updated = True
        else:
            out.append(line)
    if not updated:
        out.append(f"DATABASE_PORT={port}")
    env_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    values["DATABASE_PORT"] = str(port)


def _ensure_jwt_and_demo(values: dict[str, str]) -> None:
    import secrets

    env_path = BACKEND_ROOT / ".env"
    text = env_path.read_text(encoding="utf-8")
    additions: list[str] = []
    if not values.get("JWT_SECRET") or len(values.get("JWT_SECRET", "").strip()) < 32:
        secret = secrets.token_urlsafe(48)
        if "JWT_SECRET=" in text:
            lines = []
            for line in text.splitlines():
                if line.startswith("JWT_SECRET="):
                    lines.append(f"JWT_SECRET={secret}")
                else:
                    lines.append(line)
            text = "\n".join(lines) + "\n"
        else:
            additions.append(f"JWT_SECRET={secret}")
        values["JWT_SECRET"] = secret
    if values.get("DEMO_MODE", "").lower() != "true":
        if "DEMO_MODE=" in text:
            lines = []
            for line in text.splitlines():
                if line.startswith("DEMO_MODE="):
                    lines.append("DEMO_MODE=true")
                else:
                    lines.append(line)
            text = "\n".join(lines) + "\n"
        else:
            additions.append("DEMO_MODE=true")
        values["DEMO_MODE"] = "true"
    demo_defaults = {
        "DEMO_EMP104_PASSWORD": "Emp104Pass!",
        "DEMO_ADMIN_PASSWORD": "AdminPass123!",
        "DEMO_ANALYST_PASSWORD": "AnalystPass123!",
        "DEMO_AUDITOR_PASSWORD": "AuditorPass123!",
    }
    for key, default in demo_defaults.items():
        if not values.get(key):
            additions.append(f"{key}={default}")
            values[key] = default
    if additions:
        if not text.endswith("\n"):
            text += "\n"
        text += "\n".join(additions) + "\n"
    env_path.write_text(text, encoding="utf-8")


def _init_and_start(app_password: str) -> None:
    if not (PG_BIN / "initdb.exe").exists():
        raise SystemExit(f"PostgreSQL 16 binaries not found at {PG_BIN}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    env = _psql_env(app_password)
    pwfile = DATA_DIR.parent / ".init-pwfile"
    super_pwfile = DATA_DIR.parent / ".super-pwfile"
    super_password = "local-superuser-" + os.urandom(8).hex()
    if not (DATA_DIR / "PG_VERSION").exists():
        pwfile.write_text(super_password, encoding="utf-8")
        try:
            result = _run(
                [
                    str(PG_BIN / "initdb.exe"),
                    "-D",
                    str(DATA_DIR),
                    "-U",
                    "postgres",
                    "--auth=scram-sha-256",
                    "--pwfile",
                    str(pwfile),
                    "--encoding=UTF8",
                    "--locale=C",
                ],
                env=env,
                check=False,
            )
            if result.returncode != 0:
                raise SystemExit(result.stderr or result.stdout or "initdb failed")
        finally:
            if pwfile.exists():
                pwfile.unlink()
        conf = DATA_DIR / "postgresql.conf"
        config_text = conf.read_text(encoding="utf-8")
        config_text += (
            f"\nlisten_addresses = '127.0.0.1'\nport = {APP_PORT_FALLBACK}\n"
        )
        conf.write_text(config_text, encoding="utf-8")
        super_pwfile.write_text(super_password, encoding="utf-8")
    else:
        if super_pwfile.exists():
            super_password = super_pwfile.read_text(encoding="utf-8").strip()
        else:
            raise SystemExit("Existing local cluster found but superuser password file is missing.")

    pg_ctl = PG_BIN / "pg_ctl.exe"
    status = _run(
        [str(pg_ctl), "-D", str(DATA_DIR), "status"],
        env=env,
        check=False,
    )
    if status.returncode != 0:
        log_file = DATA_DIR / "pg.log"
        start = _run(
            [str(pg_ctl), "-D", str(DATA_DIR), "-l", str(log_file), "start"],
            env=env,
            check=False,
        )
        if start.returncode != 0:
            raise SystemExit(start.stderr or start.stdout or "pg_ctl start failed")
    for _ in range(20):
        if _try_connect("postgres", super_password, "127.0.0.1", APP_PORT_FALLBACK, "postgres"):
            break
        time.sleep(0.5)
    else:
        raise SystemExit("User-space PostgreSQL started but did not accept connections.")

    sql = f"""
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'secureai') THEN
    CREATE ROLE secureai LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD '{app_password.replace("'", "''")}';
  ELSE
    ALTER ROLE secureai WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD '{app_password.replace("'", "''")}';
  END IF;
END
$$;
SELECT 'CREATE DATABASE secureai_soc OWNER secureai'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'secureai_soc')\\gexec
SELECT 'CREATE DATABASE secureai_soc_migrate OWNER secureai'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'secureai_soc_migrate')\\gexec
GRANT ALL PRIVILEGES ON DATABASE secureai_soc TO secureai;
GRANT ALL PRIVILEGES ON DATABASE secureai_soc_migrate TO secureai;
"""
    env = _psql_env(super_password)
    sql_path = DATA_DIR / "bootstrap.sql"
    sql_path.write_text(sql, encoding="utf-8")
    try:
        result = _run(
            [
                str(PG_BIN / "psql.exe"),
                "-U",
                "postgres",
                "-h",
                "127.0.0.1",
                "-p",
                str(APP_PORT_FALLBACK),
                "-d",
                "postgres",
                "-v",
                "ON_ERROR_STOP=1",
                "-f",
                str(sql_path),
            ],
            env=env,
            check=False,
        )
        if result.returncode != 0:
            raise SystemExit(result.stderr or result.stdout or "bootstrap SQL failed")
    finally:
        if sql_path.exists():
            sql_path.unlink()


def main() -> None:
    values = _load_env()
    _ensure_jwt_and_demo(values)
    user = values.get("DATABASE_USER", "secureai")
    password = values.get("DATABASE_PASSWORD", "")
    host = values.get("DATABASE_HOST", "localhost")
    name = values.get("DATABASE_NAME", "secureai_soc")
    if not password:
        raise SystemExit("DATABASE_PASSWORD is empty in backend/.env")

    if _try_connect(user, password, host, APP_PORT_PREFERRED, name) or _try_connect(
        user, password, host, APP_PORT_PREFERRED, "postgres"
    ):
        _write_port(APP_PORT_PREFERRED, values)
        print("native_postgres=service_5432")
        print("sqlalchemy=PASS")
        return

    print("service_5432=password_authentication_failed")
    _init_and_start(password)
    if not _try_connect(user, password, "127.0.0.1", APP_PORT_FALLBACK, name):
        raise SystemExit("Application role could not connect to the user-space cluster.")
    _write_port(APP_PORT_FALLBACK, values)
    env_path = BACKEND_ROOT / ".env"
    text = env_path.read_text(encoding="utf-8")
    lines = []
    for line in text.splitlines():
        if line.startswith("DATABASE_HOST="):
            lines.append("DATABASE_HOST=127.0.0.1")
        else:
            lines.append(line)
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("native_postgres=user_space_5433")
    print("sqlalchemy=PASS")
    print(f"data_dir={DATA_DIR}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.stderr or str(exc))
