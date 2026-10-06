"""Live PostgreSQL integration. Skipped automatically when the database is unreachable."""

from __future__ import annotations

from collections.abc import Generator
from datetime import time

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.core.security import verify_password
from app.database.event_types import FILE_DOWNLOAD
from app.database.models import (
    Alert,
    AnomalyResult,
    AuditLog,
    BehaviourProfile,
    CompanyFile,
    EventFeatureSnapshot,
    Incident,
    MLPrediction,
    RiskAssessment,
    Role,
    RuleResult,
    SecurityEvent,
    User,
    UserDevice,
)
from app.database.seed import seed_roles
from app.demo.scenarios import seed_account_takeover_events, seed_low_and_slow_events
from app.detection.rules.engine import MASS_DOWNLOAD
from app.detection.service import process_security_event
from app.scripts.seed_demo import (
    seed_demo_admin,
    seed_demo_analyst,
    seed_demo_auditor,
    seed_demo_files,
    seed_demo_user,
    seed_emp104,
)
from tests.conftest import TEST_JWT_SECRET

pytestmark = pytest.mark.postgres


def _engine():
    get_settings.cache_clear()
    settings = get_settings()
    engine = create_engine(settings.sqlalchemy_database_uri, pool_pre_ping=True, poolclass=NullPool)
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        engine.dispose()
        pytest.skip("Live PostgreSQL is not reachable")
    return engine


@pytest.fixture()
def pg_db() -> Generator[Session, None, None]:
    engine = _engine()
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()
    get_settings.cache_clear()


def test_sqlalchemy_select_one(pg_db: Session) -> None:
    assert pg_db.execute(text("SELECT 1")).scalar() == 1


def test_schema_has_expected_tables(pg_db: Session) -> None:
    tables = set(inspect(pg_db.bind).get_table_names())
    expected = {
        "users",
        "roles",
        "user_roles",
        "user_sessions",
        "user_devices",
        "company_files",
        "file_permissions",
        "security_events",
        "event_feature_snapshots",
        "detection_rules",
        "rule_results",
        "behaviour_profiles",
        "risk_assessments",
        "ml_predictions",
        "anomaly_results",
        "model_versions",
        "analyst_feedback",
        "alerts",
        "incidents",
        "incident_notes",
        "incident_actions",
        "audit_logs",
        "alembic_version",
    }
    missing = expected - tables
    assert not missing, missing
    pk_tables = [name for name in expected if name != "alembic_version"]
    inspector = inspect(pg_db.bind)
    for name in pk_tables:
        assert inspector.get_pk_constraint(name)["constrained_columns"]


def test_seed_idempotency(pg_db: Session) -> None:
    seed_roles(pg_db)
    first_roles = pg_db.query(Role).count()
    seed_roles(pg_db)
    assert pg_db.query(Role).count() == first_roles
    emp = seed_emp104(pg_db, "Emp104Pass!")
    seed_emp104(pg_db, "Emp104Pass!")
    admin = seed_demo_admin(pg_db, "AdminPass123!")
    seed_demo_admin(pg_db, "AdminPass123!")
    seed_demo_analyst(pg_db, "AnalystPass123!")
    seed_demo_analyst(pg_db, "AnalystPass123!")
    seed_demo_auditor(pg_db, "AuditorPass123!")
    seed_demo_auditor(pg_db, "AuditorPass123!")
    seed_demo_files(pg_db, uploaded_by=admin.id)
    seed_demo_files(pg_db, uploaded_by=admin.id)
    assert pg_db.query(User).filter(User.email == "emp104@demo.local").count() == 1
    assert pg_db.query(User).filter(User.email == "admin@demo.local").count() == 1
    assert pg_db.query(User).filter(User.email == "analyst@demo.local").count() == 1
    assert pg_db.query(User).filter(User.email == "auditor@demo.local").count() == 1
    assert pg_db.query(CompanyFile).count() == 6
    assert emp.employee_code == "EMP-104"
    assert verify_password(emp.password_hash, "Emp104Pass!")
    assert not emp.password_hash.startswith("Emp104")


def test_account_takeover_on_postgres(pg_db: Session, monkeypatch) -> None:
    monkeypatch.setenv("JWT_SECRET", TEST_JWT_SECRET)
    get_settings.cache_clear()
    seed_roles(pg_db)
    emp = seed_emp104(pg_db, "Emp104Pass!")
    existing = (
        pg_db.query(Alert)
        .filter(Alert.user_id == emp.id, Alert.threat_type == "POSSIBLE_ACCOUNT_TAKEOVER")
        .first()
    )
    if existing is None:
        before_alerts = pg_db.query(Alert).count()
        before_incidents = pg_db.query(Incident).count()
        anchor = seed_account_takeover_events(pg_db, emp.id)
        pg_db.commit()
        expected_alerts = before_alerts + 1
        expected_incidents = before_incidents + 1
    else:
        anchor = pg_db.query(SecurityEvent).filter(SecurityEvent.id == existing.event_id).one()
        expected_alerts = pg_db.query(Alert).count()
        expected_incidents = pg_db.query(Incident).count()
    result = process_security_event(pg_db, anchor.id)
    second = process_security_event(pg_db, anchor.id)
    assert result.risk.calculation_mode == "FULL"
    assert result.risk.risk_level == "CRITICAL"
    assert result.random_forest.status == "OK"
    assert result.isolation_forest.status == "OK"
    assert result.alert is not None
    assert result.incident is not None
    assert second.alert is not None and second.alert.id == result.alert.id
    assert second.incident is not None and second.incident.id == result.incident.id
    assert pg_db.query(Alert).count() == expected_alerts
    assert pg_db.query(Incident).count() == expected_incidents
    assert pg_db.query(EventFeatureSnapshot).filter(
        EventFeatureSnapshot.reference_event_id == anchor.id
    ).count() == 1
    assert pg_db.query(MLPrediction).filter(MLPrediction.event_id == anchor.id).count() == 1
    assert pg_db.query(AnomalyResult).filter(AnomalyResult.event_id == anchor.id).count() == 1
    assert pg_db.query(RiskAssessment).filter(RiskAssessment.event_id == anchor.id).count() == 1
    assert pg_db.query(RuleResult).filter(RuleResult.event_id == anchor.id).count() >= 1
    assert pg_db.query(SecurityEvent).filter(SecurityEvent.user_id == emp.id).count() >= 18
    test_account_takeover_on_postgres.final_risk = result.risk.final_risk  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.ml_score = result.risk.ml_score  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.anomaly_score = result.risk.anomaly_score  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.rule_score = result.risk.rule_score  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.behaviour_score = result.risk.behaviour_score  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.base_risk = result.risk.base_risk  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.floor = result.risk.risk_floor_reason  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.login_hour = result.features.login_hour  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.failed = result.features.failed_logins_5_min  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.downloads = result.features.downloads_10_min  # type: ignore[attr-defined]
    test_account_takeover_on_postgres.threats = [  # type: ignore[attr-defined]
        name for name, triggered in result.rules.triggered_threats.items() if triggered
    ]
    test_account_takeover_on_postgres.shap = [  # type: ignore[attr-defined]
        factor.feature for factor in result.random_forest.explanation
    ]
    print(
        "[phase11-ato]"
        f" threats={test_account_takeover_on_postgres.threats}"
        f" ml={result.risk.ml_score}"
        f" anomaly={result.risk.anomaly_score}"
        f" rules={result.risk.rule_score}"
        f" behaviour={result.risk.behaviour_score}"
        f" weighted={result.risk.base_risk}"
        f" floor={result.risk.risk_floor_reason}"
        f" final={result.risk.final_risk}"
        f" level={result.risk.risk_level}"
        f" alerts={expected_alerts}"
        f" incidents={expected_incidents}"
        f" alert_id={result.alert.id if result.alert else None}"
        f" incident_id={result.incident.id if result.incident else None}"
    )


def _apply_emp104_style_baseline(db: Session, user: User) -> None:
    profile = (
        db.query(BehaviourProfile)
        .filter(BehaviourProfile.user_id == user.id)
        .one_or_none()
    )
    if profile is None:
        profile = BehaviourProfile(user_id=user.id)
        db.add(profile)
    profile.usual_login_start = time(9, 0)
    profile.usual_login_end = time(18, 0)
    profile.usual_city = "Pune"
    profile.usual_country = "India"
    profile.usual_locations = ["Pune"]
    profile.average_daily_downloads = 8.0
    profile.average_downloads_per_hour = 1.0
    profile.average_request_rate = 0.0
    device = (
        db.query(UserDevice)
        .filter(UserDevice.user_id == user.id, UserDevice.device_id == "OFFICE-LAPTOP-104")
        .one_or_none()
    )
    if device is None:
        db.add(
            UserDevice(
                user_id=user.id,
                device_id="OFFICE-LAPTOP-104",
                label="OFFICE-LAPTOP-104",
                is_known=True,
            )
        )
    db.commit()


def test_low_and_slow_on_postgres(pg_db: Session) -> None:
    seed_roles(pg_db)
    emp = seed_demo_user(
        pg_db,
        email="las@demo.local",
        employee_code="EMP-LAS",
        name="Low and Slow Employee",
        role_code="EMPLOYEE",
        password="LasPass123!",
    )
    _apply_emp104_style_baseline(pg_db, emp)
    existing_downloads = (
        pg_db.query(SecurityEvent)
        .filter(SecurityEvent.user_id == emp.id, SecurityEvent.event_type == FILE_DOWNLOAD)
    )
    if existing_downloads.count() == 0:
        anchor, total = seed_low_and_slow_events(pg_db, emp.id)
        pg_db.commit()
    else:
        total = existing_downloads.count()
        anchor = existing_downloads.order_by(SecurityEvent.occurred_at.desc()).first()
        assert anchor is not None
    result = process_security_event(pg_db, anchor.id)
    assert total == 144
    assert result.features.downloads_10_min < 100
    assert result.rules.triggered_threats[MASS_DOWNLOAD] is False
    assert result.risk.calculation_mode == "FULL"
    test_low_and_slow_on_postgres.final_risk = result.risk.final_risk  # type: ignore[attr-defined]
    test_low_and_slow_on_postgres.ml_score = result.risk.ml_score  # type: ignore[attr-defined]
    test_low_and_slow_on_postgres.anomaly_score = result.risk.anomaly_score  # type: ignore[attr-defined]
    test_low_and_slow_on_postgres.behaviour_score = result.behaviour.behaviour_score  # type: ignore[attr-defined]
    test_low_and_slow_on_postgres.max_10 = result.features.downloads_10_min  # type: ignore[attr-defined]
    test_low_and_slow_on_postgres.risk_level = result.risk.risk_level  # type: ignore[attr-defined]
    print(
        "[phase11-low-and-slow]"
        f" downloads={total}"
        f" max_10min={result.features.downloads_10_min}"
        f" mass_download={result.rules.triggered_threats[MASS_DOWNLOAD]}"
        f" ml={result.risk.ml_score}"
        f" anomaly={result.risk.anomaly_score}"
        f" behaviour={result.behaviour.behaviour_score}"
        f" final={result.risk.final_risk}"
        f" level={result.risk.risk_level}"
    )


def test_incident_note_writes_audit(live_client, pg_db: Session) -> None:
    seed_roles(pg_db)
    emp = seed_emp104(pg_db, "Emp104Pass!")
    analyst = seed_demo_analyst(pg_db, "AnalystPass123!")
    alert = (
        pg_db.query(Alert)
        .filter(Alert.user_id == emp.id, Alert.threat_type == "POSSIBLE_ACCOUNT_TAKEOVER")
        .first()
    )
    if alert is None:
        anchor = seed_account_takeover_events(pg_db, emp.id)
        pg_db.commit()
        process_security_event(pg_db, anchor.id)
        alert = (
            pg_db.query(Alert)
            .filter(Alert.user_id == emp.id, Alert.threat_type == "POSSIBLE_ACCOUNT_TAKEOVER")
            .one()
        )
    incident = pg_db.query(Incident).filter(Incident.alert_id == alert.id).one()
    login = _login(live_client, "analyst@demo.local", "AnalystPass123!")
    assert login.status_code == 200
    pg_db.expire_all()
    before = pg_db.query(AuditLog).count()
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    response = live_client.post(
        f"/api/v1/incidents/{incident.id}/notes",
        headers=headers,
        json={"body": "Phase 11 audit verification note."},
    )
    assert response.status_code == 200
    pg_db.expire_all()
    after = pg_db.query(AuditLog).count()
    assert after == before + 1
    row = (
        pg_db.query(AuditLog)
        .filter(
            AuditLog.action == "INCIDENT_NOTE_ADDED",
            AuditLog.resource_type == "incident",
            AuditLog.resource_id == str(incident.id),
        )
        .order_by(AuditLog.id.desc())
        .first()
    )
    assert row is not None
    assert row.actor_id == analyst.id
    assert row.timestamp is not None
    assert row.new_value is not None


def _login(client, email: str, password: str, **extra):
    payload = {"email": email, "password": password, "device_id": "OFFICE-LAPTOP-104", "city": "Pune"}
    payload.update(extra)
    return client.post("/api/v1/auth/login", json=payload)


@pytest.fixture()
def live_client() -> Generator:
    from fastapi.testclient import TestClient

    from app.database.session import get_db
    from app.main import create_app

    engine = _engine()
    LiveSession = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)

    def override_get_db() -> Generator[Session, None, None]:
        db = LiveSession()
        try:
            yield db
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    get_settings.cache_clear()
    application = create_app()
    application.dependency_overrides[get_db] = override_get_db
    with TestClient(application) as client:
        yield client
    application.dependency_overrides.clear()
    engine.dispose()
    get_settings.cache_clear()


def test_live_auth_and_rbac(live_client, pg_db: Session) -> None:
    seed_roles(pg_db)
    seed_emp104(pg_db, "Emp104Pass!")
    seed_demo_admin(pg_db, "AdminPass123!")
    seed_demo_analyst(pg_db, "AnalystPass123!")
    seed_demo_auditor(pg_db, "AuditorPass123!")
    seed_demo_files(pg_db, uploaded_by=pg_db.query(User).filter(User.email == "admin@demo.local").one().id)

    assert live_client.get("/api/v1/dashboard/overview").status_code == 401
    bad = _login(live_client, "emp104@demo.local", "wrong-password")
    assert bad.status_code == 401
    missing = _login(live_client, "nobody@demo.local", "Emp104Pass!")
    assert missing.status_code == 401

    employee = _login(live_client, "emp104@demo.local", "Emp104Pass!")
    assert employee.status_code == 200
    emp_headers = {"Authorization": f"Bearer {employee.json()['access_token']}"}
    assert live_client.get("/api/v1/dashboard/overview", headers=emp_headers).status_code == 403
    assert live_client.get("/api/v1/alerts", headers=emp_headers).status_code == 403
    files = live_client.get("/api/v1/files", headers=emp_headers)
    assert files.status_code == 200
    public = next(item for item in files.json() if item["sensitivity"] == "PUBLIC")
    restricted = next(item for item in files.json() if item["sensitivity"] == "RESTRICTED")
    viewed = live_client.get(f"/api/v1/files/{public['id']}", headers=emp_headers)
    assert viewed.status_code == 200
    downloaded = live_client.get(f"/api/v1/files/{public['id']}/download", headers=emp_headers)
    assert downloaded.status_code == 200
    denied = live_client.get(f"/api/v1/files/{restricted['id']}", headers=emp_headers)
    assert denied.status_code == 403

    analyst = _login(live_client, "analyst@demo.local", "AnalystPass123!")
    assert analyst.status_code == 200
    analyst_headers = {"Authorization": f"Bearer {analyst.json()['access_token']}"}
    overview = live_client.get("/api/v1/dashboard/overview", headers=analyst_headers)
    assert overview.status_code == 200
    body = overview.json()
    assert "summary" in body and "risk_distribution" in body
    assert live_client.get("/api/v1/users", headers=analyst_headers).status_code == 403
    incidents = live_client.get("/api/v1/incidents", headers=analyst_headers)
    assert incidents.status_code == 200
    if incidents.json():
        incident_id = incidents.json()[0]["id"]
        analyst_id = analyst.json()["user"]["id"]
        assigned = live_client.post(
            f"/api/v1/incidents/{incident_id}/assign",
            headers=analyst_headers,
            json={"assigned_to": analyst_id},
        )
        assert assigned.status_code == 200
        note = live_client.post(
            f"/api/v1/incidents/{incident_id}/notes",
            headers=analyst_headers,
            json={"body": "Live PostgreSQL investigation note."},
        )
        assert note.status_code == 200
        invalid = live_client.post(
            f"/api/v1/incidents/{incident_id}/status",
            headers=analyst_headers,
            json={"status": "CLOSED"},
        )
        assert invalid.status_code == 409
        action = live_client.post(
            f"/api/v1/incidents/{incident_id}/actions",
            headers=analyst_headers,
            json={"action_type": "LOCK_ACCOUNT", "simulate": True},
        )
        assert action.status_code == 200

    admin = _login(live_client, "admin@demo.local", "AdminPass123!")
    admin_headers = {"Authorization": f"Bearer {admin.json()['access_token']}"}
    assert live_client.get("/api/v1/dashboard/overview", headers=admin_headers).status_code == 200
    assert live_client.get("/api/v1/users", headers=admin_headers).status_code == 200

    auditor = _login(live_client, "auditor@demo.local", "AuditorPass123!")
    auditor_headers = {"Authorization": f"Bearer {auditor.json()['access_token']}"}
    assert live_client.get("/api/v1/dashboard/overview", headers=auditor_headers).status_code == 200
    assert live_client.get("/api/v1/audit", headers=auditor_headers).status_code == 200
    incidents = live_client.get("/api/v1/incidents", headers=auditor_headers)
    assert incidents.status_code == 200
    if incidents.json():
        incident_id = incidents.json()[0]["id"]
        mutate = live_client.post(
            f"/api/v1/incidents/{incident_id}/notes",
            headers=auditor_headers,
            json={"body": "auditor should not write"},
        )
        assert mutate.status_code == 403

    refresh = live_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": employee.json()["refresh_token"]},
    )
    assert refresh.status_code == 200
    logout = live_client.post(
        "/api/v1/auth/logout",
        headers=emp_headers,
        json={"refresh_token": employee.json()["refresh_token"]},
    )
    assert logout.status_code == 204
    reused = live_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": employee.json()["refresh_token"]},
    )
    assert reused.status_code == 401

