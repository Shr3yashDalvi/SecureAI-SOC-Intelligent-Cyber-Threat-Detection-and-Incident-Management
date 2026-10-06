from __future__ import annotations


def normalize_anomaly_risk(
    raw_score: float,
    *,
    inverted_p01: float,
    inverted_p99: float,
) -> float:
    """Normalize IF decision_function output; this is not attack probability."""
    inverted = -float(raw_score)
    width = max(float(inverted_p99 - inverted_p01), 1e-12)
    return min(100.0, max(0.0, (inverted - inverted_p01) / width * 100.0))
