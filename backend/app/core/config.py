from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="SecureAI SOC API", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")

    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")

    database_host: str = Field(default="localhost", alias="DATABASE_HOST")
    database_port: int = Field(default=5432, alias="DATABASE_PORT")
    database_name: str = Field(default="secureai_soc", alias="DATABASE_NAME")
    database_user: str = Field(default="secureai", alias="DATABASE_USER")
    database_password: str = Field(default="change_me", alias="DATABASE_PASSWORD")
    database_url: str | None = Field(default=None, alias="DATABASE_URL")

    frontend_origin: str = Field(
        default="http://localhost:5173",
        alias="FRONTEND_ORIGIN",
    )
    demo_mode: bool = Field(default=False, alias="DEMO_MODE")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    jwt_secret: str = Field(default="", alias="JWT_SECRET")
    jwt_issuer: str = Field(default="secureai-soc", alias="JWT_ISSUER")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, alias="REFRESH_TOKEN_EXPIRE_DAYS")

    account_lock_threshold: int = Field(default=5, alias="ACCOUNT_LOCK_THRESHOLD")
    account_lock_duration_minutes: int = Field(default=15, alias="ACCOUNT_LOCK_DURATION_MINUTES")
    demo_storage_dir: str = Field(default="demo_storage", alias="DEMO_STORAGE_DIR")
    ml_artifacts_dir: str | None = Field(default=None, alias="ML_ARTIFACTS_DIR")

    # Phase 6 / 7 detection and PRE-ML risk
    brute_force_threshold_5_min: int = Field(default=10, alias="BRUTE_FORCE_THRESHOLD_5_MIN")
    mass_download_threshold_10_min: int = Field(default=100, alias="MASS_DOWNLOAD_THRESHOLD_10_MIN")
    sensitive_download_threshold_10_min: int = Field(default=50, alias="SENSITIVE_DOWNLOAD_THRESHOLD_10_MIN")
    rule_contrib_brute_force: int = Field(default=40, alias="RULE_CONTRIB_BRUTE_FORCE")
    rule_contrib_unknown_device: int = Field(default=15, alias="RULE_CONTRIB_UNKNOWN_DEVICE")
    rule_contrib_off_hours: int = Field(default=10, alias="RULE_CONTRIB_OFF_HOURS")
    rule_contrib_new_location: int = Field(default=15, alias="RULE_CONTRIB_NEW_LOCATION")
    rule_contrib_unauthorized: int = Field(default=30, alias="RULE_CONTRIB_UNAUTHORIZED_ACCESS")
    rule_contrib_mass_download: int = Field(default=30, alias="RULE_CONTRIB_MASS_DOWNLOAD")
    rule_contrib_exfiltration: int = Field(default=25, alias="RULE_CONTRIB_EXFILTRATION")
    rule_contrib_account_takeover: int = Field(default=50, alias="RULE_CONTRIB_ACCOUNT_TAKEOVER")
    risk_weight_ml: float = Field(default=0.35, alias="RISK_WEIGHT_ML")
    risk_weight_anomaly: float = Field(default=0.25, alias="RISK_WEIGHT_ANOMALY")
    risk_weight_rules: float = Field(default=0.25, alias="RISK_WEIGHT_RULES")
    risk_weight_behaviour: float = Field(default=0.15, alias="RISK_WEIGHT_BEHAVIOUR")
    risk_floor_suspicious_login: int = Field(default=55, alias="RISK_FLOOR_SUSPICIOUS_LOGIN")
    risk_floor_unauthorized_access: int = Field(default=60, alias="RISK_FLOOR_UNAUTHORIZED_ACCESS")
    risk_floor_brute_force: int = Field(default=65, alias="RISK_FLOOR_BRUTE_FORCE")
    risk_floor_mass_download: int = Field(default=70, alias="RISK_FLOOR_MASS_DOWNLOAD")
    risk_floor_exfiltration: int = Field(default=80, alias="RISK_FLOOR_POSSIBLE_DATA_EXFILTRATION")
    risk_floor_account_takeover: int = Field(default=91, alias="RISK_FLOOR_POSSIBLE_ACCOUNT_TAKEOVER")

    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            "postgresql+psycopg://"
            f"{quote_plus(self.database_user)}:{quote_plus(self.database_password)}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )

    def require_jwt_secret(self) -> str:
        secret = self.jwt_secret.strip()
        if len(secret) < 32:
            raise RuntimeError(
                "JWT_SECRET must be set to a strong value of at least 32 characters."
            )
        return secret


@lru_cache
def get_settings() -> Settings:
    return Settings()
