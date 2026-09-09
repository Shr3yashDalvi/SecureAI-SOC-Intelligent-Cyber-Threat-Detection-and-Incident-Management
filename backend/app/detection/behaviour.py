"""Explainable behaviour deviation scoring (Phase 7).

Rules ask: did a known pattern occur?
Behaviour asks: how unusual is this for this user?
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.models import BehaviourProfile
from app.detection.schemas import BehaviourEvaluation, FeatureVector


def score_behaviour(
    db: Session,
    *,
    user_id: int | None,
    features: FeatureVector,
) -> BehaviourEvaluation:
    profile = None
    if user_id is not None:
        profile = db.query(BehaviourProfile).filter(BehaviourProfile.user_id == user_id).one_or_none()

    score = 0.0
    factors: dict = {}

    if features.is_off_hours:
        score += 20
        factors["off_hours"] = 20
    if features.is_known_device == 0 and features.login_hour is not None:
        score += 25
        factors["unknown_device"] = 25
    if features.is_new_location:
        score += 25
        factors["new_location"] = 25

    avg_daily = float(profile.average_daily_downloads) if profile else 8.0
    # Compare short-window downloads to expected share of daily baseline.
    expected_10_min = max(avg_daily / (24 * 6), 0.1)  # rough per-10-minute share
    if features.downloads_10_min > expected_10_min * 20:
        bump = min(30.0, 10 + features.downloads_10_min / 50.0)
        score += bump
        factors["download_volume_10_min"] = bump
    elif features.downloads_10_min > expected_10_min * 5:
        bump = 10.0
        score += bump
        factors["download_volume_10_min"] = bump

    # 8h volume vs daily baseline (low-and-slow signal without mass-download rule).
    if features.downloads_8h > avg_daily * 5:
        bump = min(35.0, 15 + features.downloads_8h / 10.0)
        score += bump
        factors["download_volume_8h"] = bump
    elif features.downloads_8h > avg_daily * 2:
        bump = 12.0
        score += bump
        factors["download_volume_8h"] = bump

    if features.sensitive_downloads_10_min > 0:
        bump = min(20.0, 5 + features.sensitive_downloads_10_min / 40.0)
        score += bump
        factors["sensitive_downloads"] = bump

    avg_rate = float(profile.average_request_rate) if profile else 0.0
    if avg_rate > 0 and features.requests_5_min > avg_rate * 5 * 3:
        bump = 10.0
        score += bump
        factors["request_rate"] = bump
    elif features.requests_5_min >= 50:
        bump = 8.0
        score += bump
        factors["request_rate"] = bump

    score = min(100.0, score)
    return BehaviourEvaluation(behaviour_score=score, factors=factors)
