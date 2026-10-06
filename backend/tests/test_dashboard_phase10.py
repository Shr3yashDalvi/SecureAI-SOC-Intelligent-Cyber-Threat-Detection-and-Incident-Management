from datetime import UTC, datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.models import Alert, Incident, RiskAssessment
from app.database.event_types import ADMIN_ACCESS_ATTEMPT
from app.services.events import record_security_event
from tests.conftest import create_user_with_role


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
            "device_id": "PHASE10-TEST",
            "city": "Pune",
            "country": "India",
        },
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_dashboard_overview_rbac_and_aggregations(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    credentials = {
        "analyst": ("SECURITY_ANALYST", "analyst@dash.local", "AnalystPass123!", "SOC-DASH"),
        "admin": ("ADMIN", "admin@dash.local", "AdminPass123!", "ADM-DASH"),
        "auditor": ("AUDITOR", "auditor@dash.local", "AuditorPass123!", "AUD-DASH"),
        "employee": ("EMPLOYEE", "employee@dash.local", "EmployeePass123!", "EMP-DASH"),
    }
    users = {}
    for key, (role, email, password, employee_code) in credentials.items():
        users[key] = create_user_with_role(
            sessions,
            email=email,
            password=password,
            role_code=role,
            employee_code=employee_code,
            name=f"{key.title()} Dashboard",
        )

    with sessions() as db:
        event = record_security_event(
            db,
            event_type=ADMIN_ACCESS_ATTEMPT,
            occurred_at=datetime.now(UTC),
            source_ip="10.0.0.10",
            user_id=users["employee"].id,
            device_id="UNKNOWN-DASH",
            city="Mumbai",
            resource="/admin",
        )
        db.flush()
        assessment = RiskAssessment(
            event_id=event.id,
            ml_score=100,
            anomaly_score=100,
            rule_score=100,
            behaviour_score=100,
            base_risk=100,
            final_risk=100,
            display_score=100,
            risk_level="CRITICAL",
            calculation_mode="FULL",
            completeness="FULL",
        )
        db.add(assessment)
        db.flush()
        alert = Alert(
            alert_code="ALT-DASH-001",
            event_id=event.id,
            user_id=users["employee"].id,
            risk_assessment_id=assessment.id,
            threat_type="POSSIBLE_ACCOUNT_TAKEOVER",
            risk_score=100,
            severity="CRITICAL",
            status="ESCALATED",
        )
        db.add(alert)
        db.flush()
        db.add(
            Incident(
                incident_code="INC-DASH-001",
                alert_id=alert.id,
                title="Possible Account Takeover — EMP-DASH",
                threat_type="POSSIBLE_ACCOUNT_TAKEOVER",
                severity="CRITICAL",
                risk_score=100,
                status="NEW",
            )
        )
        db.commit()

    assert client.get("/api/v1/dashboard/overview").status_code == 401
    headers = {
        key: _auth_header(client, email, password)
        for key, (_role, email, password, _code) in credentials.items()
    }
    assert (
        client.get("/api/v1/dashboard/overview", headers=headers["employee"]).status_code
        == 403
    )

    for role in ("analyst", "admin", "auditor"):
        response = client.get("/api/v1/dashboard/overview", headers=headers[role])
        assert response.status_code == 200
        payload = response.json()
        assert payload["summary"]["critical_risks"] == 1
        assert payload["summary"]["active_alerts"] == 1
        assert payload["summary"]["open_incidents"] == 1
        assert payload["summary"]["high_risk_users"] == 1
        assert payload["summary"]["total_users"] == 4
        assert payload["signal_monitor"]["calculation_mode"] == "FULL"
        assert payload["signal_monitor"]["final_risk"] == 100
        assert next(
            row["count"]
            for row in payload["risk_distribution"]
            if row["name"] == "CRITICAL"
        ) == 1
        assert next(
            row["count"]
            for row in payload["threat_distribution"]
            if row["name"] == "POSSIBLE_ACCOUNT_TAKEOVER"
        ) == 1
        assert payload["high_risk_users"][0]["employee_code"] == "EMP-DASH"
        assert len(payload["activity_trend"]) == 7
        assert payload["recent_events"]
