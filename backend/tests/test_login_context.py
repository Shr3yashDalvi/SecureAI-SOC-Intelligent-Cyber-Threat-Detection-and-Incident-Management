from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo

from app.database.models import BehaviourProfile
from app.services.login_context import is_new_location, is_off_hours


def test_off_hours_at_03_00_ist() -> None:
    occurred = datetime(2026, 9, 9, 3, 0, tzinfo=ZoneInfo("Asia/Kolkata")).astimezone(UTC)
    assert is_off_hours(occurred, time(9, 0), time(18, 0)) is True


def test_within_hours_at_10_00_ist() -> None:
    occurred = datetime(2026, 9, 9, 10, 0, tzinfo=ZoneInfo("Asia/Kolkata")).astimezone(UTC)
    assert is_off_hours(occurred, time(9, 0), time(18, 0)) is False


def test_new_location_vs_pune_baseline() -> None:
    profile = BehaviourProfile(
        user_id=1,
        usual_city="Pune",
        usual_country="India",
    )
    assert (
        is_new_location(city="Berlin", country="Germany", location=None, profile=profile)
        is True
    )
    assert (
        is_new_location(city="Pune", country="India", location=None, profile=profile)
        is False
    )
