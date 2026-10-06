"""Phase 9 dataset, model, SHAP, FULL risk, fallback, and ML API tests."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import joblib
import pandas as pd
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.detection.risk import calculate_full_risk, calculate_pre_ml_risk
from app.detection.service import process_security_event
from app.detection.rules.engine import POSSIBLE_ACCOUNT_TAKEOVER
from app.detection.schemas import FeatureVector
from app.database.models import AnomalyResult, MLPrediction, RiskAssessment
from app.database.event_types import LOGIN_SUCCESS
from app.ml.features import IF_FEATURES, RF_FEATURES
from app.ml.inference import run_isolation_forest, run_ml_inference, run_random_forest
from app.ml.registry import ModelRegistry, get_model_registry
from app.services.events import record_security_event
from ml.config.features import TARGET_LEAKAGE_COLUMNS
from ml.dataset.generate_dataset import generate
from ml.dataset.validate_dataset import validate_dataset
from ml.training.common import ARTIFACT_DIR, DATA_DIR, file_sha256
from tests.conftest import create_user_with_role


def _auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
            "device_id": "OFFICE-LAPTOP-104",
            "city": "Pune",
        },
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def _normal_vector() -> FeatureVector:
    return FeatureVector(
        failed_logins_5_min=0,
        failed_logins_30_min=0,
        login_hour=11,
        is_off_hours=0,
        is_known_device=1,
        is_new_location=0,
        downloads_10_min=1,
        sensitive_downloads_10_min=0,
        admin_access_attempt=0,
        restricted_access_attempt=0,
        requests_5_min=3,
        bytes_transferred=120_000,
        downloads_8h=8,
        sensitive_downloads_8h=0,
    )


def _attack_vector() -> FeatureVector:
    return FeatureVector(
        failed_logins_5_min=18,
        failed_logins_30_min=18,
        login_hour=3,
        is_off_hours=1,
        is_known_device=0,
        is_new_location=1,
        downloads_10_min=110,
        sensitive_downloads_10_min=110,
        admin_access_attempt=1,
        restricted_access_attempt=0,
        requests_5_min=110,
        bytes_transferred=112_640,
        downloads_8h=110,
        sensitive_downloads_8h=110,
    )


def test_dataset_contract_and_employee_isolation() -> None:
    report = validate_dataset()
    assert report["valid"] is True
    assert report["employee_overlap"] == 0
    assert report["target_leakage_check"] is True
    assert report["feature_count"] == 14
    assert not (set(RF_FEATURES) & TARGET_LEAKAGE_COLUMNS)
    assert not (set(IF_FEATURES) & TARGET_LEAKAGE_COLUMNS)


def test_dataset_generation_is_reproducible(tmp_path: Path) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    generate(first)
    generate(second)
    for filename in (
        "secureai_train.csv",
        "secureai_test.csv",
        "secureai_low_and_slow.csv",
        "employee_split.json",
    ):
        assert file_sha256(first / filename) == file_sha256(second / filename)


def test_random_forest_artifact_and_probability() -> None:
    bundle = joblib.load(ARTIFACT_DIR / "random_forest.joblib")
    assert bundle["feature_order"] == RF_FEATURES
    model = bundle["model"]
    frame = pd.read_csv(DATA_DIR / "secureai_test.csv")
    probability = model.predict_proba(frame[RF_FEATURES].iloc[:2])
    assert probability.shape == (2, 2)

    normal = run_random_forest(_normal_vector())
    attack = run_random_forest(_attack_vector())
    assert normal.status == "OK"
    assert attack.status == "OK"
    assert normal.prediction in {"NORMAL", "ATTACK"}
    assert attack.prediction in {"NORMAL", "ATTACK"}
    assert normal.ml_score is not None and 0 <= normal.ml_score <= 100
    assert attack.ml_score is not None and 0 <= attack.ml_score <= 100


def test_isolation_forest_raw_and_normalized_outputs() -> None:
    bundle = joblib.load(ARTIFACT_DIR / "isolation_forest.joblib")
    assert bundle["feature_order"] == IF_FEATURES
    normal = run_isolation_forest(_normal_vector())
    anomaly = run_isolation_forest(_attack_vector())
    for result in (normal, anomaly):
        assert result.status == "OK"
        assert result.raw_anomaly_score is not None
        assert result.normalized_anomaly_risk is not None
        assert 0 <= result.normalized_anomaly_risk <= 100


def test_shap_explanation_preserves_feature_names() -> None:
    result = run_random_forest(_attack_vector())
    assert result.status == "OK"
    assert result.explanation
    assert all(factor.feature in RF_FEATURES for factor in result.explanation)
    assert all(isinstance(factor.contribution, float) for factor in result.explanation)
    assert all("prediction" in factor.direction for factor in result.explanation)


def test_full_risk_formula_floor_and_mode() -> None:
    result = calculate_full_risk(
        ml_score=80,
        anomaly_score=60,
        rule_score=40,
        behaviour_score=20,
        triggered_threats={},
    )
    assert result.base_risk == 56.0
    assert result.final_risk == 56.0
    assert result.calculation_mode == "FULL"
    assert result.risk_level == "MEDIUM"

    floored = calculate_full_risk(
        ml_score=10,
        anomaly_score=10,
        rule_score=10,
        behaviour_score=10,
        triggered_threats={POSSIBLE_ACCOUNT_TAKEOVER: True},
    )
    assert floored.base_risk == 10.0
    assert floored.final_risk == 91.0
    assert floored.risk_floor_applied is True
    assert floored.risk_level == "CRITICAL"


def test_missing_artifacts_are_unavailable_not_zero(tmp_path: Path) -> None:
    registry = ModelRegistry(artifact_dir=tmp_path)
    registry.load()
    result = run_ml_inference(_attack_vector(), registry=registry)
    assert result.full_available is False
    assert result.random_forest.status == "ML_MODEL_UNAVAILABLE"
    assert result.random_forest.ml_score is None
    assert result.isolation_forest.status == "ML_MODEL_UNAVAILABLE"
    assert result.isolation_forest.normalized_anomaly_risk is None
    fallback = calculate_pre_ml_risk(
        rule_score=100,
        behaviour_score=80,
        triggered_threats={},
    )
    assert fallback.calculation_mode == "PRE_ML"
    assert fallback.ml_score is None
    assert fallback.anomaly_score is None


def test_pipeline_persists_pre_ml_fallback(
    auth_client: tuple[TestClient, sessionmaker],
    tmp_path: Path,
    monkeypatch,
) -> None:
    _client, sessions = auth_client
    user = create_user_with_role(
        sessions,
        email="fallback@ml.local",
        password="FallbackPass123!",
        role_code="EMPLOYEE",
        employee_code="EMP-FALLBACK",
    )
    unavailable = ModelRegistry(artifact_dir=tmp_path)
    unavailable.load()
    monkeypatch.setattr(
        "app.detection.service.get_model_registry",
        lambda: unavailable,
    )
    with sessions() as db:
        event = record_security_event(
            db,
            event_type=LOGIN_SUCCESS,
            occurred_at=datetime(2026, 10, 6, 10, 0, tzinfo=UTC),
            source_ip="10.0.0.8",
            user_id=user.id,
            device_id="OFFICE-FALLBACK",
            city="Pune",
            country="India",
        )
        db.commit()
        result = process_security_event(db, event.id)
        assert result.risk.calculation_mode == "PRE_ML"
        assert result.risk.ml_score is None
        assert result.risk.anomaly_score is None
        assert db.query(RiskAssessment).one().calculation_mode == "PRE_ML"
        assert db.query(MLPrediction).one().status == "ML_MODEL_UNAVAILABLE"
        assert db.query(AnomalyResult).one().status == "ML_MODEL_UNAVAILABLE"


def test_registry_metadata_matches_artifacts() -> None:
    registry = get_model_registry()
    assert registry.full_ready is True
    assert registry.rf_metadata is not None
    assert registry.if_metadata is not None
    assert registry.rf_metadata["feature_order"] == RF_FEATURES
    assert registry.if_metadata["feature_order"] == IF_FEATURES
    evaluation = json.loads(
        (ARTIFACT_DIR / "evaluation.json").read_text(encoding="utf-8")
    )
    assert evaluation["held_out_rows"] == 1260


def test_ml_api_rbac(
    auth_client: tuple[TestClient, sessionmaker],
) -> None:
    client, sessions = auth_client
    roles = {
        "admin": ("ADMIN", "admin@ml.local", "AdminPass123!", "ADM-ML"),
        "analyst": (
            "SECURITY_ANALYST",
            "analyst@ml.local",
            "AnalystPass123!",
            "SOC-ML",
        ),
        "auditor": ("AUDITOR", "auditor@ml.local", "AuditorPass123!", "AUD-ML"),
        "employee": ("EMPLOYEE", "employee@ml.local", "EmployeePass123!", "EMP-ML"),
    }
    headers: dict[str, dict[str, str]] = {}
    for key, (role, email, password, employee_code) in roles.items():
        create_user_with_role(
            sessions,
            email=email,
            password=password,
            role_code=role,
            employee_code=employee_code,
        )
        headers[key] = _auth_header(client, email, password)

    assert client.get("/api/v1/ml/status").status_code == 401
    assert client.get("/api/v1/ml/status", headers=headers["employee"]).status_code == 403
    for role in ("admin", "analyst", "auditor"):
        response = client.get("/api/v1/ml/status", headers=headers[role])
        assert response.status_code == 200
        assert response.json()["calculation_mode"] == "FULL"
