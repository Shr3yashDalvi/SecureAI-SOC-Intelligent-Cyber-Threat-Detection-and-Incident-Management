from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings


def test_settings_builds_database_url() -> None:
    get_settings.cache_clear()
    settings = Settings(
        DATABASE_HOST="db.example",
        DATABASE_PORT=5432,
        DATABASE_NAME="secureai_soc",
        DATABASE_USER="secureai",
        DATABASE_PASSWORD="change_me",
        DATABASE_URL="",
    )
    assert settings.sqlalchemy_database_uri.startswith("postgresql+psycopg://secureai:")
    assert "@db.example:5432/secureai_soc" in settings.sqlalchemy_database_uri
    get_settings.cache_clear()


def test_settings_encodes_special_password_characters() -> None:
    get_settings.cache_clear()
    settings = Settings(
        DATABASE_HOST="localhost",
        DATABASE_PORT=5432,
        DATABASE_NAME="secureai_soc",
        DATABASE_USER="secureai",
        DATABASE_PASSWORD="p@ss:word/1",
        DATABASE_URL="",
    )
    assert "p%40ss%3Aword%2F1" in settings.sqlalchemy_database_uri
    assert "p@ss:word/1" not in settings.sqlalchemy_database_uri
    get_settings.cache_clear()


def test_health_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_database_connected(db_client: TestClient) -> None:
    response = db_client.get("/api/v1/health/database")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}
