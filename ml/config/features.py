"""Authoritative Phase 9 feature contracts.

Names and physical units mirror ``backend/app/detection/features.py``.
In particular, ``bytes_transferred`` is bytes, never megabytes.
"""

from __future__ import annotations

DATASET_VERSION = "secureai-appsec-v1"
RANDOM_STATE = 104
RF_MODEL_VERSION = "secureai-rf-v1"
IF_MODEL_VERSION = "secureai-if-v1"

CORE_FEATURES = [
    "failed_logins_5_min",
    "failed_logins_30_min",
    "login_hour",
    "is_off_hours",
    "is_known_device",
    "is_new_location",
    "downloads_10_min",
    "sensitive_downloads_10_min",
    "admin_access_attempt",
    "restricted_access_attempt",
    "requests_5_min",
    "bytes_transferred",
]

LONG_TERM_FEATURES = [
    "downloads_8h",
    "sensitive_downloads_8h",
]

RF_FEATURES = list(CORE_FEATURES)
IF_FEATURES = [*CORE_FEATURES, *LONG_TERM_FEATURES]
ALL_FEATURES = list(IF_FEATURES)

BINARY_FEATURES = [
    "is_off_hours",
    "is_known_device",
    "is_new_location",
    "admin_access_attempt",
    "restricted_access_attempt",
]

COUNT_FEATURES = [
    "failed_logins_5_min",
    "failed_logins_30_min",
    "downloads_10_min",
    "sensitive_downloads_10_min",
    "requests_5_min",
    "downloads_8h",
    "sensitive_downloads_8h",
]

NON_FEATURE_COLUMNS = [
    "employee_id",
    "snapshot_time",
    "label",
    "scenario_type",
    "split",
]

TARGET_LEAKAGE_COLUMNS = {
    "label",
    "attack_type",
    "scenario_name",
    "scenario_type",
    "risk_level",
    "rule_result",
    "rule_score",
    "final_risk",
    "employee_id",
    "username",
}

KNOWN_SCENARIOS = (
    "NORMAL",
    "BRUTE_FORCE",
    "SUSPICIOUS_LOGIN",
    "UNAUTHORIZED_ACCESS",
    "MASS_DOWNLOAD",
    "POSSIBLE_DATA_EXFILTRATION",
    "POSSIBLE_ACCOUNT_TAKEOVER",
)

LOW_AND_SLOW_SCENARIO = "LOW_AND_SLOW_EXFILTRATION"
