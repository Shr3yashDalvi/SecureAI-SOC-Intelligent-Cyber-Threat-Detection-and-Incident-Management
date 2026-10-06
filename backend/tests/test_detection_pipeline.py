"""Phase 5–7 detection pipeline tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, time
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.event_types import (
    ADMIN_ACCESS_ATTEMPT,
    FILE_DOWNLOAD,
    LOGIN_FAILED,
    LOGIN_SUCCESS,
    NEW_LOCATION_LOGIN,
    OFF_HOURS_LOGIN,
    UNKNOWN_DEVICE_LOGIN,
)
from app.database.models import (
    Alert,
    BehaviourProfile,
    EventFeatureSnapshot,
    Incident,
    AnomalyResult,
    MLPrediction,
    RiskAssessment,
    RuleResult,
    SecurityEvent,
    UserDevice,
)
from app.detection.features import compute_features_at
from app.detection.risk import calculate_pre_ml_risk, risk_level_for_score
from app.detection.rules.engine import (
    BRUTE_FORCE,
    MASS_DOWNLOAD,
    POSSIBLE_ACCOUNT_TAKEOVER,
    POSSIBLE_DATA_EXFILTRATION,
    SUSPICIOUS_LOGIN,
    UNAUTHORIZED_ACCESS,
    evaluate_rules,
)
from app.detection.schemas import FeatureVector
from app.detection.service import process_security_event
from app.services.events import record_security_event
from tests.conftest import create_user_with_role, seed_emp104_baseline

IST = ZoneInfo("Asia/Kolkata")


def _evt(
    db,
    *,
    user_id: int,
    event_type: str,
    occurred_at: datetime,
    device_id: str | None = None,
    city: str | None = None,
    country: str | None = None,
    location: str | None = None,
    metadata: dict | None = None,
) -> SecurityEvent:
    return record_security_event(
        db,
        event_type=event_type,
        occurred_at=occurred_at,
        source_ip="203.0.113.10",
        user_id=user_id,
        device_id=device_id,
        city=city,
        country=country,
        location=location or city,
        resource="/test",
        metadata=metadata or {},
    )


def test_feature_failed_login_windows(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        end = datetime(2026, 9, 9, 3, 0, tzinfo=IST).astimezone(UTC)
        for i in range(18):
            _evt(
                db,
                user_id=user.id,
                event_type=LOGIN_FAILED,
                occurred_at=end - timedelta(minutes=4, seconds=i),
            )
        # Outside 5 minutes
        _evt(
            db,
            user_id=user.id,
            event_type=LOGIN_FAILED,
            occurred_at=end - timedelta(minutes=20),
        )
        db.commit()
        features = compute_features_at(db, user_id=user.id, reference_time=end)
        assert features.failed_logins_5_min == 18
        assert features.failed_logins_30_min == 19


def test_feature_login_context_and_devices(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        night = datetime(2026, 9, 9, 3, 0, tzinfo=IST).astimezone(UTC)
        _evt(
            db,
            user_id=user.id,
            event_type=LOGIN_SUCCESS,
            occurred_at=night,
            device_id="UNKNOWN-LAPTOP-991",
            city="Berlin",
            country="Germany",
        )
        _evt(db, user_id=user.id, event_type=UNKNOWN_DEVICE_LOGIN, occurred_at=night, device_id="UNKNOWN-LAPTOP-991")
        _evt(db, user_id=user.id, event_type=OFF_HOURS_LOGIN, occurred_at=night)
        _evt(db, user_id=user.id, event_type=NEW_LOCATION_LOGIN, occurred_at=night, city="Berlin")
        db.commit()
        features = compute_features_at(db, user_id=user.id, reference_time=night)
        assert features.login_hour == 3
        assert features.is_off_hours == 1
        assert features.is_known_device == 0
        assert features.is_new_location == 1

        day = datetime(2026, 9, 9, 10, 0, tzinfo=IST).astimezone(UTC)
        _evt(
            db,
            user_id=user.id,
            event_type=LOGIN_SUCCESS,
            occurred_at=day,
            device_id="OFFICE-LAPTOP-104",
            city="Pune",
            country="India",
        )
        db.commit()
        normal = compute_features_at(db, user_id=user.id, reference_time=day)
        assert normal.is_known_device == 1
        assert normal.is_new_location == 0
        assert normal.is_off_hours == 0


def test_feature_downloads_and_admin(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        end = datetime(2026, 9, 9, 12, 0, tzinfo=IST).astimezone(UTC)
        for i in range(110):
            _evt(
                db,
                user_id=user.id,
                event_type=FILE_DOWNLOAD,
                occurred_at=end - timedelta(seconds=i),
                metadata={"sensitivity": "CONFIDENTIAL", "file_size_bytes": 100},
            )
        _evt(
            db,
            user_id=user.id,
            event_type=ADMIN_ACCESS_ATTEMPT,
            occurred_at=end - timedelta(minutes=1),
        )
        db.commit()
        features = compute_features_at(db, user_id=user.id, reference_time=end)
        assert features.downloads_10_min == 110
        assert features.sensitive_downloads_10_min == 110
        assert features.admin_access_attempt == 1
        assert features.bytes_transferred == 11000
        assert features.requests_5_min >= 110


def test_feature_idempotent_snapshot(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        now = datetime(2026, 9, 9, 12, 0, tzinfo=IST).astimezone(UTC)
        event = _evt(db, user_id=user.id, event_type=LOGIN_FAILED, occurred_at=now)
        db.commit()
        first = process_security_event(db, event.id)
        second = process_security_event(db, event.id)
        assert first.snapshot.id == second.snapshot.id
        assert db.query(EventFeatureSnapshot).filter_by(reference_event_id=event.id).count() == 1
        assert db.query(RiskAssessment).filter_by(event_id=event.id).count() == 1


def test_rules_brute_force_and_mass(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        event = _evt(
            db,
            user_id=user.id,
            event_type=LOGIN_FAILED,
            occurred_at=datetime.now(UTC),
        )
        db.commit()
        low = FeatureVector(failed_logins_5_min=3)
        high = FeatureVector(failed_logins_5_min=18)
        assert evaluate_rules(db, features=low, reference_event=event).triggered_threats[BRUTE_FORCE] is False
        assert evaluate_rules(db, features=high, reference_event=event).triggered_threats[BRUTE_FORCE] is True

        mass = FeatureVector(downloads_10_min=110, sensitive_downloads_10_min=110)
        assert evaluate_rules(db, features=mass, reference_event=event).triggered_threats[MASS_DOWNLOAD] is True
        assert evaluate_rules(db, features=mass, reference_event=event).triggered_threats[
            POSSIBLE_DATA_EXFILTRATION
        ] is True


def test_rules_suspicious_and_false_positive(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        event = _evt(db, user_id=user.id, event_type=LOGIN_SUCCESS, occurred_at=datetime.now(UTC))
        db.commit()
        attack = FeatureVector(
            has_login_context=1,
            is_off_hours=1,
            is_known_device=0,
            is_new_location=1,
            login_hour=3,
        )
        assert evaluate_rules(db, features=attack, reference_event=event).triggered_threats[SUSPICIOUS_LOGIN]

        mild = FeatureVector(has_login_context=1, is_off_hours=1, is_known_device=1, is_new_location=0, login_hour=23)
        mild_eval = evaluate_rules(db, features=mild, reference_event=event)
        assert mild_eval.triggered_threats[SUSPICIOUS_LOGIN] is False
        assert mild_eval.triggered_threats[POSSIBLE_ACCOUNT_TAKEOVER] is False


def test_risk_bands_and_floors() -> None:
    assert risk_level_for_score(25) == "SAFE"
    assert risk_level_for_score(26) == "LOW"
    assert risk_level_for_score(50) == "LOW"
    assert risk_level_for_score(51) == "MEDIUM"
    assert risk_level_for_score(75) == "MEDIUM"
    assert risk_level_for_score(76) == "HIGH"
    assert risk_level_for_score(90) == "HIGH"
    assert risk_level_for_score(91) == "CRITICAL"
    assert risk_level_for_score(100) == "CRITICAL"

    unauthorized = calculate_pre_ml_risk(
        rule_score=10,
        behaviour_score=10,
        triggered_threats={UNAUTHORIZED_ACCESS: True},
    )
    assert unauthorized.final_risk >= 60
    assert unauthorized.ml_score is None
    assert unauthorized.anomaly_score is None
    assert unauthorized.calculation_mode == "PRE_ML"

    ato = calculate_pre_ml_risk(
        rule_score=20,
        behaviour_score=20,
        triggered_threats={POSSIBLE_ACCOUNT_TAKEOVER: True, BRUTE_FORCE: True},
    )
    assert ato.final_risk >= 91
    assert ato.risk_level == "CRITICAL"
    assert ato.final_risk <= 100


def test_account_takeover_integration(auth_client: tuple[TestClient, sessionmaker]) -> None:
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
        for et in (UNKNOWN_DEVICE_LOGIN, OFF_HOURS_LOGIN, NEW_LOCATION_LOGIN):
            _evt(
                db,
                user_id=user.id,
                event_type=et,
                occurred_at=login_at,
                device_id="UNKNOWN-LAPTOP-991",
                city="Mumbai",
            )
        _evt(
            db,
            user_id=user.id,
            event_type=ADMIN_ACCESS_ATTEMPT,
            occurred_at=login_at + timedelta(minutes=2),
        )
        # 650 confidential downloads across 10 minutes after login
        for i in range(650):
            _evt(
                db,
                user_id=user.id,
                event_type=FILE_DOWNLOAD,
                occurred_at=login_at + timedelta(minutes=3, seconds=i % 600),
                metadata={"sensitivity": "CONFIDENTIAL", "file_size_bytes": 2048, "file_name": f"f-{i}.pdf"},
            )
        anchor = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.user_id == user.id, SecurityEvent.event_type == FILE_DOWNLOAD)
            .order_by(SecurityEvent.occurred_at.desc())
            .first()
        )
        db.commit()
        assert anchor is not None
        result = process_security_event(db, anchor.id)

        f = result.features
        assert f.failed_logins_5_min >= 18
        assert f.failed_logins_30_min >= 18
        assert f.login_hour == 3
        assert f.is_off_hours == 1
        assert f.is_known_device == 0
        assert f.is_new_location == 1
        assert f.downloads_10_min >= 100
        assert f.sensitive_downloads_10_min > 0
        assert f.admin_access_attempt == 1

        threats = result.rules.triggered_threats
        assert threats[BRUTE_FORCE]
        assert threats[SUSPICIOUS_LOGIN]
        assert threats[UNAUTHORIZED_ACCESS]
        assert threats[MASS_DOWNLOAD]
        assert threats[POSSIBLE_DATA_EXFILTRATION]
        assert threats[POSSIBLE_ACCOUNT_TAKEOVER]
        assert result.rules.rule_score <= 100
        assert result.risk.final_risk >= 91
        assert result.risk.risk_level == "CRITICAL"
        assert result.risk.ml_score is not None
        assert 0 <= result.risk.ml_score <= 100
        assert result.risk.anomaly_score is not None
        assert 0 <= result.risk.anomaly_score <= 100
        assert result.risk.calculation_mode == "FULL"
        assert result.random_forest.status == "OK"
        assert result.random_forest.explanation
        assert result.isolation_forest.status == "OK"
        assert db.query(Alert).count() == 1
        assert db.query(Incident).count() == 1
        assert db.query(MLPrediction).count() == 1
        assert db.query(AnomalyResult).count() == 1
        assert result.alert is not None
        assert result.incident is not None
        assert result.alert.threat_type == POSSIBLE_ACCOUNT_TAKEOVER
        assert result.alert.severity == "CRITICAL"
        assert result.incident.status == "NEW"
        second = process_security_event(db, anchor.id)
        assert db.query(Alert).count() == 1
        assert db.query(Incident).count() == 1
        assert db.query(MLPrediction).count() == 1
        assert db.query(AnomalyResult).count() == 1
        assert second.alert is not None and second.alert.id == result.alert.id
        assert second.incident is not None and second.incident.id == result.incident.id

        # expose scores for review summary via attributes
        test_account_takeover_integration.rule_score = result.rules.rule_score  # type: ignore[attr-defined]
        test_account_takeover_integration.behaviour_score = result.behaviour.behaviour_score  # type: ignore[attr-defined]
        test_account_takeover_integration.base_risk = result.risk.base_risk  # type: ignore[attr-defined]
        test_account_takeover_integration.final_risk = result.risk.final_risk  # type: ignore[attr-defined]
        test_account_takeover_integration.floor = result.risk.risk_floor_reason  # type: ignore[attr-defined]
        test_account_takeover_integration.ml_score = result.risk.ml_score  # type: ignore[attr-defined]
        test_account_takeover_integration.anomaly_score = result.risk.anomaly_score  # type: ignore[attr-defined]
        test_account_takeover_integration.raw_anomaly_score = result.isolation_forest.raw_anomaly_score  # type: ignore[attr-defined]
        test_account_takeover_integration.threats = [  # type: ignore[attr-defined]
            name for name, triggered in threats.items() if triggered
        ]
        test_account_takeover_integration.shap_factors = [  # type: ignore[attr-defined]
            factor.feature for factor in result.random_forest.explanation
        ]


def test_low_and_slow_integration(auth_client: tuple[TestClient, sessionmaker]) -> None:
    _client, sessions = auth_client
    user = seed_emp104_baseline(sessions)
    with sessions() as db:
        start = datetime(2026, 9, 9, 9, 0, tzinfo=IST).astimezone(UTC)
        # ~18 downloads/hour for 8 hours = 144, spaced so no 10-min window hits 100
        total = 0
        for hour in range(8):
            for n in range(18):
                _evt(
                    db,
                    user_id=user.id,
                    event_type=FILE_DOWNLOAD,
                    occurred_at=start + timedelta(hours=hour, minutes=n * 3),
                    device_id="OFFICE-LAPTOP-104",
                    city="Pune",
                    metadata={"sensitivity": "INTERNAL", "file_size_bytes": 500},
                )
                total += 1
        # Trusted daytime login context
        _evt(
            db,
            user_id=user.id,
            event_type=LOGIN_SUCCESS,
            occurred_at=start,
            device_id="OFFICE-LAPTOP-104",
            city="Pune",
            country="India",
        )
        anchor = (
            db.query(SecurityEvent)
            .filter(SecurityEvent.user_id == user.id, SecurityEvent.event_type == FILE_DOWNLOAD)
            .order_by(SecurityEvent.occurred_at.desc())
            .first()
        )
        db.commit()
        assert anchor is not None
        result = process_security_event(db, anchor.id)
        assert result.features.downloads_10_min < 100
        assert result.rules.triggered_threats[MASS_DOWNLOAD] is False
        assert result.features.downloads_8h >= 100
        assert result.behaviour.behaviour_score > 10
        assert result.random_forest.status == "OK"
        assert result.random_forest.ml_score is not None
        assert 0 <= result.random_forest.ml_score <= 100
        assert result.isolation_forest.status == "OK"
        assert result.isolation_forest.raw_anomaly_score is not None
        assert result.isolation_forest.normalized_anomaly_risk is not None
        assert 0 <= result.isolation_forest.normalized_anomaly_risk <= 100
        assert result.risk.calculation_mode == "FULL"
        assert 0 <= result.risk.final_risk <= 100

        normal_login = datetime(2026, 9, 8, 10, 0, tzinfo=IST).astimezone(UTC)
        _evt(
            db,
            user_id=user.id,
            event_type=LOGIN_SUCCESS,
            occurred_at=normal_login,
            device_id="OFFICE-LAPTOP-104",
            city="Pune",
            country="India",
        )
        quiet = _evt(
            db,
            user_id=user.id,
            event_type=FILE_DOWNLOAD,
            occurred_at=normal_login + timedelta(minutes=5),
            device_id="OFFICE-LAPTOP-104",
            city="Pune",
            metadata={"sensitivity": "INTERNAL", "file_size_bytes": 100},
        )
        db.commit()
        normal = process_security_event(db, quiet.id)
        assert result.behaviour.behaviour_score > normal.behaviour.behaviour_score

        test_low_and_slow_integration.total_downloads = total  # type: ignore[attr-defined]
        test_low_and_slow_integration.max_10 = result.features.downloads_10_min  # type: ignore[attr-defined]
        test_low_and_slow_integration.behaviour = result.behaviour.behaviour_score  # type: ignore[attr-defined]
        test_low_and_slow_integration.normal_behaviour = normal.behaviour.behaviour_score  # type: ignore[attr-defined]
        test_low_and_slow_integration.ml_score = result.risk.ml_score  # type: ignore[attr-defined]
        test_low_and_slow_integration.anomaly_score = result.risk.anomaly_score  # type: ignore[attr-defined]
        test_low_and_slow_integration.final_risk = result.risk.final_risk  # type: ignore[attr-defined]
        test_low_and_slow_integration.risk_level = result.risk.risk_level  # type: ignore[attr-defined]
        print(
            "[phase11-low-and-slow-sqlite]"
            f" downloads={total}"
            f" max_10min={result.features.downloads_10_min}"
            f" ml={result.risk.ml_score}"
            f" anomaly={result.risk.anomaly_score}"
            f" behaviour={result.behaviour.behaviour_score}"
            f" final={result.risk.final_risk}"
            f" level={result.risk.risk_level}"
        )
