from app.database.base import Base
from app.database.event_types import ALL_EVENT_TYPES, LOGIN_FAILED
import app.database.models  # noqa: F401


def test_metadata_registers_core_tables() -> None:
    tables = set(Base.metadata.tables.keys())
    expected = {
        "users",
        "roles",
        "user_roles",
        "user_sessions",
        "user_devices",
        "company_files",
        "file_permissions",
        "security_events",
        "detection_rules",
        "rule_results",
        "ml_predictions",
        "anomaly_results",
        "behaviour_profiles",
        "risk_assessments",
        "alerts",
        "incidents",
        "incident_notes",
        "incident_actions",
        "audit_logs",
        "model_versions",
        "analyst_feedback",
    }
    assert expected.issubset(tables)


def test_security_event_uses_occurred_at() -> None:
    columns = {column.name for column in Base.metadata.tables["security_events"].columns}
    assert "occurred_at" in columns
    assert "received_at" in columns
    assert "city" in columns
    assert "country" in columns
    assert "timestamp" not in columns


def test_risk_assessment_has_floor_fields() -> None:
    columns = {column.name for column in Base.metadata.tables["risk_assessments"].columns}
    assert "base_risk" in columns
    assert "risk_floor_applied" in columns
    assert "risk_floor_reason" in columns


def test_event_type_constants_include_research_set() -> None:
    assert LOGIN_FAILED in ALL_EVENT_TYPES
    assert "OFF_HOURS_LOGIN" in ALL_EVENT_TYPES
    assert "MASS_FILE_DOWNLOAD" in ALL_EVENT_TYPES


def test_demo_mode_defaults_false(monkeypatch) -> None:
    from app.core.config import Settings, get_settings

    monkeypatch.setenv("DEMO_MODE", "false")
    get_settings.cache_clear()
    settings = Settings(_env_file=None)
    assert settings.demo_mode is False
    get_settings.cache_clear()
