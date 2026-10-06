"""Live feature contracts validated against artifact metadata."""

RF_FEATURES = [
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

IF_FEATURES = [
    *RF_FEATURES,
    "downloads_8h",
    "sensitive_downloads_8h",
]

FEATURE_SCHEMA_VERSION = "secureai-appsec-v1"
