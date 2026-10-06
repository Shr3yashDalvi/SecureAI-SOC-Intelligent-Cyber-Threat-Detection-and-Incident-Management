"""Phase 8 alert, incident, RBAC, and audit tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.alerts.service import apply_alert_policy
from app.database.event_types import FILE_DOWNLOAD, LOGIN_FAILED, LOGIN_SUCCESS
from app.database.models import Alert, AuditLog, Incident, RiskAssessment, RuleResult, SecurityEvent
from app.detection.rules.engine import BRUTE_FORCE, POSSIBLE_ACCOUNT_TAKEOVER
from app.detection.service import process_security_event
from app.services.events import record_security_event
from tests.conftest import create_user_with_role, seed_emp104_baseline
from tests.test_detection_pipeline import _evt

IST = ZoneInfo("Asia/Kolkata")


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    login = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password, "device_id": "OFFICE-LAPTOP-104", "city": "Pune"},
    )
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def _seed_roles(sessions: sessionmaker) -> dict[str, tuple[str, str]]:
    create_user_with_role(
        sessions,
        email="analyst@demo.local",
        password="AnalystPass123!",
        role_code="SECURITY_ANALYST",
        employee_code="SOC-001",
        name="Analyst One",
    )
    create_user_with_role(
        sessions,
        email="admin@demo.local",
        password="AdminPass123!",
        role_code="ADMIN",
        employee_code="ADM-001",
        name="Admin One",
    )
    create_user_with_role(
        sessions,
        email="auditor@demo.local",
        password="AuditorPass123!",
        role_code="AUDITOR",
        employee_code="AUD-001",
        name="Auditor One",
    )
    return {
        "analyst": ("analyst@demo.local", "AnalystPass123!"),
        "admin": ("admin@demo.local", "AdminPass123!"),
        "auditor": ("auditor@demo.local", "AuditorPass123!"),
    }


def _make_assessment(
    db,
    *,
    user_id: int,
    level: str,
    score: int,
    threat: str | None = None,
) -> RiskAssessment:
    event = record_security_event(
        db,
        event_type=LOGIN_SUCCESS,
        occurred_at=datetime.now(UTC),
        source_ip="10.0.0.8",
        user_id=user_id,
        device_id="OFFICE-LAPTOP-104",
        city="Pune",
    )
    if threat:
        db.add(
            RuleResult(
                event_id=event.id,
                rule_code="RULE-TEST",
                triggered=True,
                score_contribution=20,
                details={"threat_type": threat},
            )
        )
    row = RiskAssessment(
        event_id=event.id,
        rule_score=float(score),
        behaviour_score=20.0,
        ml_score=None,
        anomaly_score=None,
        base_risk=float(score),
        final_risk=float(score),
        display_score=score,
        risk_level=level,
        calculation_mode="PRE_ML",
        completeness="PARTIAL",
        weight_profile={"mode": "PRE_ML"},
    )
    db.add(row)
    db.flush()
    return row


def test_policy_safe_low_medium_high_critical(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        for level, score, alerts, incidents in (
            ("SAFE", 20, 0, 0),
            ("LOW", 40, 0, 0),
            ("MEDIUM", 60, 0, 0),
            ("HIGH", 80, 1, 0),
            ("CRITICAL", 95, 1, 1),
        ):
            assessment = _make_assessment(db, user_id=user.id, level=level, score=score, threat=BRUTE_FORCE)
            alert, incident = apply_alert_policy(db, assessment)
            db.commit()
            assert (1 if alert else 0) == alerts, level
            assert (1 if incident else 0) == incidents, level
            again_alert, again_incident = apply_alert_policy(db, assessment)
            db.commit()
            if alert:
                assert again_alert is not None and again_alert.id == alert.id
            if incident:
                assert again_incident is not None and again_incident.id == incident.id


def test_high_alert_can_be_escalated(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    creds = _seed_roles(sessions)
    with sessions() as db:
        assessment = _make_assessment(db, user_id=user.id, level="HIGH", score=82, threat=BRUTE_FORCE)
        alert, incident = apply_alert_policy(db, assessment)
        db.commit()
        assert alert is not None
        assert incident is None
        alert_id = alert.id

    headers = _auth_header(client, *creds["analyst"])
    patched = client.patch(f"/api/v1/alerts/{alert_id}", headers=headers, json={"status": "ESCALATED"})
    assert patched.status_code == 200, patched.text
    assert patched.json()["incident_id"] is not None


def test_incident_happy_path_and_false_positive(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    creds = _seed_roles(sessions)
    analyst_headers = _auth_header(client, *creds["analyst"])
    with sessions() as db:
        analyst = db.query(Alert).count()
        _ = analyst
        from app.database.models import User

        analyst_user = db.query(User).filter(User.email == "analyst@demo.local").one()
        assessment = _make_assessment(
            db, user_id=user.id, level="CRITICAL", score=94, threat=POSSIBLE_ACCOUNT_TAKEOVER
        )
        alert, incident = apply_alert_policy(db, assessment)
        db.commit()
        assert incident is not None
        incident_id = incident.id
        analyst_id = analyst_user.id

    assigned = client.post(
        f"/api/v1/incidents/{incident_id}/assign",
        headers=analyst_headers,
        json={"assigned_to": analyst_id},
    )
    assert assigned.status_code == 200, assigned.text
    assert assigned.json()["status"] == "ASSIGNED"

    investigating = client.post(
        f"/api/v1/incidents/{incident_id}/status",
        headers=analyst_headers,
        json={"status": "UNDER_INVESTIGATION"},
    )
    assert investigating.json()["status"] == "UNDER_INVESTIGATION"

    for nxt in ("CONFIRMED_THREAT", "CONTAINED", "RESOLVED", "CLOSED"):
        resp = client.post(
            f"/api/v1/incidents/{incident_id}/status",
            headers=analyst_headers,
            json={"status": nxt},
        )
        assert resp.status_code == 200, resp.text
        assert resp.json()["status"] == nxt

    with sessions() as db:
        second = _make_assessment(db, user_id=user.id, level="CRITICAL", score=93, threat=BRUTE_FORCE)
        _alert, incident2 = apply_alert_policy(db, second)
        db.commit()
        assert incident2 is not None
        fp_id = incident2.id

    client.post(f"/api/v1/incidents/{fp_id}/assign", headers=analyst_headers, json={"assigned_to": analyst_id})
    client.post(
        f"/api/v1/incidents/{fp_id}/status",
        headers=analyst_headers,
        json={"status": "UNDER_INVESTIGATION"},
    )
    fp = client.post(f"/api/v1/incidents/{fp_id}/false-positive", headers=analyst_headers)
    assert fp.status_code == 200
    assert fp.json()["status"] == "FALSE_POSITIVE"
    closed = client.post(
        f"/api/v1/incidents/{fp_id}/status",
        headers=analyst_headers,
        json={"status": "CLOSED"},
    )
    assert closed.json()["status"] == "CLOSED"

    invalid = client.post(
        f"/api/v1/incidents/{fp_id}/status",
        headers=analyst_headers,
        json={"status": "NEW"},
    )
    assert invalid.status_code == 409
    assert invalid.json()["error"]["code"] == "INVALID_TRANSITION"


def test_invalid_new_to_closed(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    creds = _seed_roles(sessions)
    with sessions() as db:
        assessment = _make_assessment(db, user_id=user.id, level="CRITICAL", score=91, threat=BRUTE_FORCE)
        _alert, incident = apply_alert_policy(db, assessment)
        db.commit()
        assert incident is not None
        incident_id = incident.id
    headers = _auth_header(client, *creds["admin"])
    resp = client.patch(
        f"/api/v1/incidents/{incident_id}/status",
        headers=headers,
        json={"status": "CLOSED"},
    )
    assert resp.status_code == 409
    assert resp.json()["error"]["code"] == "INVALID_TRANSITION"


def test_notes_actions_and_audit(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    creds = _seed_roles(sessions)
    headers = _auth_header(client, *creds["analyst"])
    admin_headers = _auth_header(client, *creds["admin"])
    with sessions() as db:
        assessment = _make_assessment(
            db, user_id=user.id, level="CRITICAL", score=96, threat=POSSIBLE_ACCOUNT_TAKEOVER
        )
        _alert, incident = apply_alert_policy(db, assessment)
        db.commit()
        assert incident is not None
        incident_id = incident.id
        alert_id = _alert.id if _alert else 0

    ack = client.post(f"/api/v1/alerts/{alert_id}/acknowledge", headers=headers)
    assert ack.status_code == 200
    note = client.post(
        f"/api/v1/incidents/{incident_id}/notes",
        headers=headers,
        json={"body": "Multiple authentication failures followed by confidential downloads."},
    )
    assert note.status_code == 200
    action = client.post(
        f"/api/v1/incidents/{incident_id}/actions",
        headers=headers,
        json={"action_type": "LOCK_ACCOUNT"},
    )
    assert action.status_code == 200
    assert action.json()["status"] == "RECOMMENDED"
    simulated = client.post(
        f"/api/v1/incidents/{incident_id}/actions",
        headers=admin_headers,
        json={"action_type": "BLOCK_IP", "approve": True, "simulate": True},
    )
    assert simulated.status_code == 200
    assert simulated.json()["status"] == "SIMULATED"

    audit = client.get("/api/v1/audit", headers=_auth_header(client, *creds["auditor"]))
    assert audit.status_code == 200
    actions = {row["action"] for row in audit.json()}
    assert "ALERT_CREATED" in actions
    assert "INCIDENT_CREATED" in actions
    assert "ALERT_ACKNOWLEDGED" in actions
    assert "INCIDENT_NOTE_ADDED" in actions
    assert "INCIDENT_ACTION_RECORDED" in actions


def test_rbac_alerts_incidents(auth_client: tuple[TestClient, sessionmaker]) -> None:
    client, sessions = auth_client
    emp = seed_emp104_baseline(sessions)
    creds = _seed_roles(sessions)
    emp_headers = _auth_header(client, "emp104@demo.local", "Emp104Pass!")
    analyst = _auth_header(client, *creds["analyst"])
    auditor = _auth_header(client, *creds["auditor"])
    admin = _auth_header(client, *creds["admin"])

    assert client.get("/api/v1/alerts").status_code == 401
    assert client.get("/api/v1/incidents").status_code == 401
    assert client.get("/api/v1/alerts", headers=emp_headers).status_code == 403
    assert client.get("/api/v1/incidents", headers=emp_headers).status_code == 403

    with sessions() as db:
        assessment = _make_assessment(db, user_id=emp.id, level="CRITICAL", score=99, threat=BRUTE_FORCE)
        apply_alert_policy(db, assessment)
        db.commit()

    assert client.get("/api/v1/alerts", headers=analyst).status_code == 200
    assert client.get("/api/v1/incidents", headers=admin).status_code == 200
    incidents = client.get("/api/v1/incidents", headers=auditor)
    assert incidents.status_code == 200
    incident_id = incidents.json()[0]["id"]
    mutate = client.post(
        f"/api/v1/incidents/{incident_id}/notes",
        headers=auditor,
        json={"body": "auditor should not write"},
    )
    assert mutate.status_code == 403
    alerts = client.get("/api/v1/alerts", headers=auditor)
    assert alerts.status_code == 200


def test_account_takeover_creates_single_alert_incident(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        login_at = datetime(2026, 8, 18, 3, 0, tzinfo=IST).astimezone(UTC)
        for i in range(18):
            _evt(
                db,
                user_id=user.id,
                event_type=LOGIN_FAILED,
                occurred_at=login_at - timedelta(seconds=15 + i * 15),
            )
        _evt(
            db,
            user_id=user.id,
            event_type=LOGIN_SUCCESS,
            occurred_at=login_at,
            device_id="UNKNOWN-LAPTOP-991",
            city="Mumbai",
            country="India",
            location="Mumbai",
        )
        _evt(db, user_id=user.id, event_type="ADMIN_ACCESS_ATTEMPT", occurred_at=login_at + timedelta(minutes=2))
        for i in range(110):
            _evt(
                db,
                user_id=user.id,
                event_type=FILE_DOWNLOAD,
                occurred_at=login_at + timedelta(minutes=3, seconds=i),
                metadata={"sensitivity": "CONFIDENTIAL", "file_size_bytes": 1024},
            )
        anchor = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.user_id == user.id, SecurityEvent.event_type == FILE_DOWNLOAD)
            .order_by(SecurityEvent.occurred_at.desc())
            .first()
        )
        db.commit()
        assert anchor is not None
        first = process_security_event(db, anchor.id)
        second = process_security_event(db, anchor.id)
        assert first.alert is not None
        assert first.incident is not None
        assert first.alert.threat_type == POSSIBLE_ACCOUNT_TAKEOVER
        assert first.risk.risk_level == "CRITICAL"
        assert first.risk.ml_score is not None
        assert 0 <= first.risk.ml_score <= 100
        assert first.risk.anomaly_score is not None
        assert 0 <= first.risk.anomaly_score <= 100
        assert first.risk.calculation_mode == "FULL"
        assert first.random_forest.explanation
        assert db.query(Alert).count() == 1
        assert db.query(Incident).count() == 1
        assert second.alert is not None and second.alert.id == first.alert.id
        assert second.incident is not None and second.incident.id == first.incident.id
        assert first.incident.status == "NEW"
        test_account_takeover_creates_single_alert_incident.alert_id = first.alert.id  # type: ignore[attr-defined]
        test_account_takeover_creates_single_alert_incident.incident_id = first.incident.id  # type: ignore[attr-defined]
        test_account_takeover_creates_single_alert_incident.final_risk = first.risk.final_risk  # type: ignore[attr-defined]
