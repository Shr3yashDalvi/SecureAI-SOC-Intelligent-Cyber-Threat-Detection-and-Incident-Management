from datetime import UTC, datetime, timedelta

import jwt
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password, verify_password
from app.database.event_types import (
    ACCOUNT_LOCKED,
    LOGIN_FAILED,
    LOGIN_SUCCESS,
    NEW_LOCATION_LOGIN,
    OFF_HOURS_LOGIN,
    UNKNOWN_DEVICE_LOGIN,
)
from app.database.models import SecurityEvent, User
from tests.conftest import TEST_JWT_SECRET, create_user_with_role, seed_emp104_baseline


def _login(
    client: TestClient,
    *,
    email: str,
    password: str,
    device_id: str | None = None,
    city: str | None = None,
    country: str | None = None,
) -> object:
    payload: dict = {"email": email, "password": password}
    if device_id is not None:
        payload["device_id"] = device_id
    if city is not None:
        payload["city"] = city
    if country is not None:
        payload["country"] = country
    return client.post("/api/v1/auth/login", json=payload)


def test_password_hashing_roundtrip() -> None:
    digest = hash_password("CorrectHorseBattery")
    assert digest != "CorrectHorseBattery"
    assert verify_password(digest, "CorrectHorseBattery")
    assert not verify_password(digest, "wrong")


def test_successful_login_issues_tokens(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    response = _login(client, email="emp@demo.local", password="Password123!")
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 1800
    assert body["access_token"]
    assert body["refresh_token"]
    assert body["user"]["role"] == "EMPLOYEE"

    claims = jwt.decode(
        body["access_token"],
        TEST_JWT_SECRET,
        algorithms=["HS256"],
        issuer="secureai-soc",
    )
    assert claims["role"] == "EMPLOYEE"
    assert "sub" in claims
    assert "sid" in claims
    assert "exp" in claims


def test_wrong_password_creates_login_failed(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    user = create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    response = _login(client, email="emp@demo.local", password="nope")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"

    with sessions() as db:
        events = db.query(SecurityEvent).filter(SecurityEvent.user_id == user.id).all()
        assert any(event.event_type == LOGIN_FAILED for event in events)


def test_successful_login_creates_login_success(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    user = create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    response = _login(client, email="emp@demo.local", password="Password123!")
    assert response.status_code == 200
    with sessions() as db:
        events = db.query(SecurityEvent).filter(SecurityEvent.user_id == user.id).all()
        assert any(event.event_type == LOGIN_SUCCESS for event in events)


def test_refresh_and_logout(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    login = _login(client, email="emp@demo.local", password="Password123!").json()
    refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": login["refresh_token"]},
    )
    assert refresh.status_code == 200
    new_refresh = refresh.json()["refresh_token"]
    assert new_refresh != login["refresh_token"]

    headers = {"Authorization": f"Bearer {refresh.json()['access_token']}"}
    logout = client.post(
        "/api/v1/auth/logout",
        headers=headers,
        json={"refresh_token": new_refresh},
    )
    assert logout.status_code == 204

    reuse = client.post("/api/v1/auth/refresh", json={"refresh_token": new_refresh})
    assert reuse.status_code == 401


def test_logout_all_revokes_sessions(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    first = _login(client, email="emp@demo.local", password="Password123!").json()
    second = _login(client, email="emp@demo.local", password="Password123!").json()
    headers = {"Authorization": f"Bearer {first['access_token']}"}
    response = client.post("/api/v1/auth/logout-all", headers=headers)
    assert response.status_code == 204

    assert client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": first["refresh_token"]},
    ).status_code == 401
    assert client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": second["refresh_token"]},
    ).status_code == 401


def test_invalid_access_token_returns_401(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, _sessions = auth_client
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer not-a-token"},
    )
    assert response.status_code == 401


def test_expired_access_token_returns_401(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    user = create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    expired = jwt.encode(
        {
            "sub": str(user.id),
            "role": "EMPLOYEE",
            "sid": "1",
            "iss": "secureai-soc",
            "exp": datetime.now(UTC) - timedelta(minutes=1),
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired}"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_EXPIRED"


def test_account_lock_after_threshold(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    user = create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    for _ in range(5):
        assert _login(client, email="emp@demo.local", password="bad").status_code == 401

    with sessions() as db:
        locked = db.query(User).filter(User.id == user.id).one()
        assert locked.is_locked is True
        events = [e.event_type for e in db.query(SecurityEvent).filter(SecurityEvent.user_id == user.id)]
        assert ACCOUNT_LOCKED in events
        assert events.count(LOGIN_FAILED) >= 5

    locked_login = _login(client, email="emp@demo.local", password="Password123!")
    assert locked_login.status_code == 401
    assert locked_login.json()["error"]["code"] == "ACCOUNT_LOCKED"


def test_rbac_employee_forbidden_on_admin_probe(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    create_user_with_role(
        sessions,
        email="emp@demo.local",
        password="Password123!",
        role_code="EMPLOYEE",
        employee_code="EMP-001",
    )
    create_user_with_role(
        sessions,
        email="admin@demo.local",
        password="AdminPass123!",
        role_code="ADMIN",
        employee_code="ADM-001",
    )

    emp_token = _login(client, email="emp@demo.local", password="Password123!").json()["access_token"]
    denied = client.get(
        "/api/v1/admin/probe",
        headers={"Authorization": f"Bearer {emp_token}"},
    )
    assert denied.status_code == 403
    assert denied.json()["error"]["code"] == "FORBIDDEN"

    with sessions() as db:
        types = [e.event_type for e in db.query(SecurityEvent).all()]
        assert "ADMIN_ACCESS_ATTEMPT" in types

    admin_token = _login(client, email="admin@demo.local", password="AdminPass123!").json()[
        "access_token"
    ]
    allowed = client.get(
        "/api/v1/admin/probe",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert allowed.status_code == 200
    assert allowed.json()["status"] == "ok"


def test_admin_can_create_user(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    create_user_with_role(
        sessions,
        email="admin@demo.local",
        password="AdminPass123!",
        role_code="ADMIN",
        employee_code="ADM-001",
    )
    token = _login(client, email="admin@demo.local", password="AdminPass123!").json()["access_token"]
    response = client.post(
        "/api/v1/users",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "New Employee",
            "email": "new@demo.local",
            "password": "NewPass123!",
            "role": "EMPLOYEE",
            "employee_code": "EMP-200",
        },
    )
    assert response.status_code == 201
    assert response.json()["employee_code"] == "EMP-200"


def test_unusual_login_context_events_for_emp104(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions, password="Emp104Pass!")

    # Trusted device + Pune should not emit UNKNOWN/NEW location.
    normal = _login(
        client,
        email="emp104@demo.local",
        password="Emp104Pass!",
        device_id="OFFICE-LAPTOP-104",
        city="Pune",
        country="India",
    )
    assert normal.status_code == 200

    unusual = _login(
        client,
        email="emp104@demo.local",
        password="Emp104Pass!",
        device_id="ATTACKER-PHONE-99",
        city="Berlin",
        country="Germany",
    )
    assert unusual.status_code == 200

    with sessions() as db:
        types = {e.event_type for e in db.query(SecurityEvent).all()}
        assert LOGIN_SUCCESS in types
        assert UNKNOWN_DEVICE_LOGIN in types
        assert NEW_LOCATION_LOGIN in types
