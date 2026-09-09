from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.event_types import (
    ADMIN_ACCESS_ATTEMPT,
    FILE_DOWNLOAD,
    FILE_VIEW,
    RESTRICTED_RESOURCE_ACCESS,
    SENSITIVE_FILE_ACCESS,
)
from app.database.models import CompanyFile, SecurityEvent
from app.files.service import demo_storage_root
from tests.conftest import create_user_with_role, seed_emp104_baseline


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password, "device_id": "OFFICE-LAPTOP-104", "city": "Pune"},
    )
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _seed_files(session_factory: sessionmaker) -> dict[str, int]:
    root = demo_storage_root()
    mapping: dict[str, int] = {}
    specs = [
        ("company-handbook.pdf", "PUBLIC", "Public handbook"),
        ("employee-policy.pdf", "INTERNAL", "Employee policy"),
        ("financial-report-q3.pdf", "CONFIDENTIAL", "Confidential finance"),
        ("admin-user-export.csv", "RESTRICTED", "Restricted export"),
    ]
    with session_factory() as db:
        for name, classification, description in specs:
            path = root / name
            payload = f"demo:{name}".encode()
            path.write_bytes(payload)
            row = CompanyFile(
                name=name,
                description=description,
                storage_path=name,
                classification=classification,
                byte_size=len(payload),
            )
            db.add(row)
            db.flush()
            mapping[name] = row.id
        db.commit()
    return mapping


def test_employee_lists_files(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions)
    _seed_files(sessions)
    headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")
    response = client.get("/api/v1/files", headers=headers)
    assert response.status_code == 200
    names = {item["name"] for item in response.json()}
    assert "employee-policy.pdf" in names
    assert "admin-user-export.csv" in names
    policy = next(item for item in response.json() if item["name"] == "employee-policy.pdf")
    assert policy["can_view"] is True
    assert policy["can_download"] is True
    restricted = next(item for item in response.json() if item["name"] == "admin-user-export.csv")
    assert restricted["can_view"] is False
    assert restricted["can_download"] is False


def test_view_and_download_allowed_files(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions)
    ids = _seed_files(sessions)
    headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")

    view = client.get(f"/api/v1/files/{ids['employee-policy.pdf']}", headers=headers)
    assert view.status_code == 200
    assert view.json()["sensitivity"] == "INTERNAL"

    download = client.get(f"/api/v1/files/{ids['employee-policy.pdf']}/download", headers=headers)
    assert download.status_code == 200
    assert b"demo:employee-policy.pdf" in download.content

    with sessions() as db:
        types = [e.event_type for e in db.query(SecurityEvent).all()]
        assert FILE_VIEW in types
        assert FILE_DOWNLOAD in types


def test_confidential_denied_creates_sensitive_event(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions)
    ids = _seed_files(sessions)
    headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")
    response = client.get(f"/api/v1/files/{ids['financial-report-q3.pdf']}", headers=headers)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FILE_ACCESS_DENIED"
    with sessions() as db:
        types = [e.event_type for e in db.query(SecurityEvent).all()]
        assert SENSITIVE_FILE_ACCESS in types
        assert RESTRICTED_RESOURCE_ACCESS not in types


def test_restricted_denied_creates_restricted_event(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions)
    ids = _seed_files(sessions)
    headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")
    response = client.get(f"/api/v1/files/{ids['admin-user-export.csv']}", headers=headers)
    assert response.status_code == 403
    with sessions() as db:
        event = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.event_type == RESTRICTED_RESOURCE_ACCESS)
            .one()
        )
        assert event.event_metadata["file_name"] == "admin-user-export.csv"
        assert event.event_metadata["actual_role"] == "EMPLOYEE"


def test_admin_probe_events(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions)
    create_user_with_role(
        sessions,
        email="admin@demo.local",
        password="AdminPass123!",
        role_code="ADMIN",
        employee_code="ADM-001",
    )
    emp_headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")
    denied = client.get("/api/v1/admin/probe", headers=emp_headers)
    assert denied.status_code == 403

    admin_headers = _auth_header(client, "admin@demo.local", "AdminPass123!")
    allowed = client.get("/api/v1/admin/probe", headers=admin_headers)
    assert allowed.status_code == 200

    with sessions() as db:
        attempts = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.event_type == ADMIN_ACCESS_ATTEMPT)
            .all()
        )
        assert len(attempts) == 1


def test_unauthenticated_and_missing_file(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    assert client.get("/api/v1/files").status_code == 401
    seed_emp104_baseline(sessions)
    headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")
    missing = client.get("/api/v1/files/99999", headers=headers)
    assert missing.status_code == 404


def test_download_cannot_escape_demo_storage(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions)
    create_user_with_role(
        sessions,
        email="admin@demo.local",
        password="AdminPass123!",
        role_code="ADMIN",
        employee_code="ADM-001",
    )
    with sessions() as db:
        db.add(
            CompanyFile(
                name="evil.txt",
                description="traversal attempt metadata",
                storage_path="../../evil.txt",
                classification="PUBLIC",
                byte_size=1,
            )
        )
        db.commit()
        file_id = db.query(CompanyFile).filter(CompanyFile.name == "evil.txt").one().id

    headers = _auth_header(client, "admin@demo.local", "AdminPass123!")
    response = client.get(f"/api/v1/files/{file_id}/download", headers=headers)
    assert response.status_code in {403, 404}

    root = demo_storage_root()
    outside = (root / ".." / ".." / "etc" / "passwd").resolve()
    assert str(root) not in str(outside) or not str(outside).startswith(str(root))


def test_emp104_demo_checkpoint(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    seed_emp104_baseline(sessions)
    ids = _seed_files(sessions)
    headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")

    assert client.get(f"/api/v1/files/{ids['employee-policy.pdf']}", headers=headers).status_code == 200
    assert (
        client.get(f"/api/v1/files/{ids['employee-policy.pdf']}/download", headers=headers).status_code
        == 200
    )
    assert client.get(f"/api/v1/files/{ids['admin-user-export.csv']}", headers=headers).status_code == 403
    assert client.get("/api/v1/admin/probe", headers=headers).status_code == 403

    with sessions() as db:
        types = {e.event_type for e in db.query(SecurityEvent).all()}
        assert FILE_VIEW in types
        assert FILE_DOWNLOAD in types
        assert RESTRICTED_RESOURCE_ACCESS in types
        assert ADMIN_ACCESS_ATTEMPT in types

    activity = client.get("/api/v1/portal/activity", headers=headers)
    assert activity.status_code == 200
    assert len(activity.json()) >= 3
