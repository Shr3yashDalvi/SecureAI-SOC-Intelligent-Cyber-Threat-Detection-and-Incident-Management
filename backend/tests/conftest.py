from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy.ext.compiler import compiles

from app.core.config import get_settings
from app.core.security import hash_password
from app.database.base import Base
from app.database.models import BehaviourProfile, Role, User, UserDevice, UserRole
from app.database.seed import ROLE_SEEDS
from app.database.session import get_db
from app.main import create_app
import app.database.models  # noqa: F401


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(_type, _compiler, **_kw):  # type: ignore[no-untyped-def]
    return "JSON"


TEST_JWT_SECRET = "test-jwt-secret-key-with-32-plus-chars!!"


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    get_settings.cache_clear()
    application = create_app()
    with TestClient(application) as test_client:
        yield test_client
    get_settings.cache_clear()


@pytest.fixture()
def db_client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    """Health/database test using an in-memory SQLite stand-in for SELECT 1."""
    get_settings.cache_clear()
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    application = create_app()
    application.dependency_overrides[get_db] = override_get_db

    with TestClient(application) as test_client:
        from sqlalchemy import text

        with TestingSessionLocal() as session:
            session.execute(text("SELECT 1"))
        yield test_client

    application.dependency_overrides.clear()
    get_settings.cache_clear()


@pytest.fixture()
def auth_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JWT_SECRET", TEST_JWT_SECRET)
    monkeypatch.setenv("DEMO_MODE", "false")
    monkeypatch.setenv("ACCOUNT_LOCK_THRESHOLD", "5")
    monkeypatch.setenv("ACCOUNT_LOCK_DURATION_MINUTES", "15")
    get_settings.cache_clear()


@pytest.fixture()
def auth_client(auth_env: None) -> Generator[tuple[TestClient, sessionmaker], None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _set_sqlite_fk(dbapi_connection, _connection_record):  # type: ignore[no-untyped-def]
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    with TestingSessionLocal() as db:
        for code, description in ROLE_SEEDS:
            db.add(Role(code=code, description=description))
        db.commit()

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    application = create_app()
    application.dependency_overrides[get_db] = override_get_db

    with TestClient(application) as test_client:
        yield test_client, TestingSessionLocal

    application.dependency_overrides.clear()
    get_settings.cache_clear()


def create_user_with_role(
    session_factory: sessionmaker,
    *,
    email: str,
    password: str,
    role_code: str,
    employee_code: str,
    name: str = "Test User",
) -> User:
    with session_factory() as db:
        role = db.query(Role).filter(Role.code == role_code).one()
        user = User(
            employee_code=employee_code,
            name=name,
            email=email.lower(),
            password_hash=hash_password(password),
            is_active=True,
            is_locked=False,
        )
        db.add(user)
        db.flush()
        db.add(UserRole(user_id=user.id, role_id=role.id))
        db.commit()
        db.refresh(user)
        return user


def seed_emp104_baseline(session_factory: sessionmaker, password: str = "Emp104Pass!") -> User:
    from datetime import time

    user = create_user_with_role(
        session_factory,
        email="emp104@demo.local",
        password=password,
        role_code="EMPLOYEE",
        employee_code="EMP-104",
        name="Employee 104",
    )
    with session_factory() as db:
        db.add(
            BehaviourProfile(
                user_id=user.id,
                usual_login_start=time(9, 0),
                usual_login_end=time(18, 0),
                usual_city="Pune",
                usual_country="India",
                usual_locations=["Pune"],
                average_daily_downloads=8.0,
            )
        )
        db.add(
            UserDevice(
                user_id=user.id,
                device_id="OFFICE-LAPTOP-104",
                label="OFFICE-LAPTOP-104",
                is_known=True,
            )
        )
        db.commit()
    return user
