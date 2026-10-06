"""Phase 11 hardening tests that do not require live PostgreSQL."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import QueuePool

from app.core.config import get_settings
from app.core.security import hash_password, verify_password
from app.database.session import engine, get_db
from app.detection.risk import calculate_full_risk, calculate_pre_ml_risk
from app.detection.service import process_security_event
from app.main import create_app
from app.ml.registry import ModelRegistry
from app.database.event_types import LOGIN_SUCCESS
from app.database.models import AnomalyResult, MLPrediction, RiskAssessment
from app.ml.inference import run_isolation_forest, run_random_forest
from app.services.events import record_security_event
from tests.conftest import TEST_JWT_SECRET, create_user_with_role
from datetime import UTC, datetime


def test_engine_reuses_a_connection_pool() -> None:
    assert isinstance(engine.pool, QueuePool)
    assert engine.pool.size() == 5


def test_passwords_are_argon2() -> None:
    digest = hash_password("Phase11Pass!")
    assert digest.startswith("$argon2")
    assert "Phase11Pass!" not in digest
    assert verify_password(digest, "Phase11Pass!")


def test_full_risk_weights_unchanged() -> None:
    result = calculate_full_risk(
        ml_score=100,
        anomaly_score=100,
        rule_score=100,
        behaviour_score=100,
        triggered_threats={},
    )
    assert result.base_risk == 100
    assert result.weight_profile["ml"] == 0.35
    assert result.weight_profile["anomaly"] == 0.25
    assert result.weight_profile["rules"] == 0.25
    assert result.weight_profile["behaviour"] == 0.15
    fallback = calculate_pre_ml_risk(rule_score=40, behaviour_score=20, triggered_threats={})
    assert fallback.calculation_mode == "PRE_ML"
    assert fallback.ml_score is None


def test_database_error_does_not_leak_secrets() -> None:
    get_settings.cache_clear()

    def boom() -> Generator[Session, None, None]:
        raise OperationalError(
            "postgresql://secureai:super-secret-password@localhost:5432/secureai_soc",
            {},
            Exception("password=super-secret-password JWT_SECRET=abc"),
        )
        yield  # pragma: no cover

    application = create_app()
    application.dependency_overrides[get_db] = boom
    with TestClient(application, raise_server_exceptions=False) as client:
        response = client.get("/api/v1/health/database")
    application.dependency_overrides.clear()
    get_settings.cache_clear()
    assert response.status_code == 503
    body = response.text
    assert "super-secret-password" not in body
    assert "JWT_SECRET" not in body
    assert "postgresql://" not in body
    assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"


def test_missing_artifacts_are_not_zero(
    auth_client: tuple[TestClient, sessionmaker],
    tmp_path: Path,
    monkeypatch,
) -> None:
    client, sessions = auth_client
    create_user_with_role(
        sessions,
        email="analyst@phase11.local",
        password="AnalystPass123!",
        role_code="SECURITY_ANALYST",
        employee_code="SOC-P11",
    )
    unavailable = ModelRegistry(artifact_dir=tmp_path)
    unavailable.load()
    monkeypatch.setattr("app.ml.router.get_model_registry", lambda: unavailable)
    monkeypatch.setattr("app.detection.service.get_model_registry", lambda: unavailable)
    rf = run_random_forest({"failed_logins_5_min": 1}, registry=unavailable)
    isolation = run_isolation_forest({"failed_logins_5_min": 1}, registry=unavailable)
    assert rf.status == "ML_MODEL_UNAVAILABLE"
    assert rf.ml_score is None
    assert isolation.status == "ML_MODEL_UNAVAILABLE"
    assert isolation.normalized_anomaly_risk is None

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@phase11.local", "password": "AnalystPass123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    status = client.get("/api/v1/ml/status", headers=headers)
    assert status.status_code == 200
    payload = status.json()
    assert payload["calculation_mode"] == "PRE_ML"
    assert payload["random_forest"]["status"] == "ML_MODEL_UNAVAILABLE"
    assert payload["isolation_forest"]["status"] == "ML_MODEL_UNAVAILABLE"

    user = create_user_with_role(
        sessions,
        email="fallback11@demo.local",
        password="FallbackPass123!",
        role_code="EMPLOYEE",
        employee_code="EMP-P11",
    )
    with sessions() as db:
        event = record_security_event(
            db,
            event_type=LOGIN_SUCCESS,
            occurred_at=datetime(2026, 10, 6, 10, 0, tzinfo=UTC),
            source_ip="10.0.0.11",
            user_id=user.id,
            device_id="OFFICE-P11",
            city="Pune",
            country="India",
        )
        db.commit()
        result = process_security_event(db, event.id)
        assert result.risk.calculation_mode == "PRE_ML"
        assert result.risk.ml_score is None
        assert result.risk.anomaly_score is None
        assert db.query(MLPrediction).filter(MLPrediction.event_id == event.id).one().status == (
            "ML_MODEL_UNAVAILABLE"
        )
        assert db.query(AnomalyResult).filter(AnomalyResult.event_id == event.id).one().status == (
            "ML_MODEL_UNAVAILABLE"
        )
        risk = (
            db.query(RiskAssessment)
            .filter(RiskAssessment.event_id == event.id)
            .one()
        )
        assert risk.final_risk is not None
        assert 0 <= risk.final_risk <= 100
        assert risk.calculation_mode == "PRE_ML"
        assert risk.ml_score is None
        assert risk.anomaly_score is None
        assert result.risk.final_risk == risk.final_risk


def test_jwt_secret_not_defaulted_to_empty() -> None:
    get_settings.cache_clear()
    assert TEST_JWT_SECRET
    assert len(TEST_JWT_SECRET) >= 32
