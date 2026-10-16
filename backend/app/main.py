from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.auth.deps import client_ip
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.database.event_types import RESTRICTED_RESOURCE_ACCESS
from app.database.session import SessionLocal
from app.ml.registry import get_model_registry
from app.services.events import record_security_event

# Import models so Alembic and metadata stay complete when the app starts.
import app.database.models  # noqa: F401


@asynccontextmanager
async def lifespan(_app: FastAPI):
    configure_logging()
    logger = get_logger("app.main")
    settings = get_settings()
    logger.info("Starting %s (%s)", settings.app_name, settings.app_env)
    model_status = get_model_registry().status()
    logger.info(
        "ML registry: RF=%s IF=%s mode=%s",
        model_status["random_forest"]["status"],
        model_status["isolation_forest"]["status"],
        model_status["calculation_mode"],
    )
    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        version="0.11.0",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin, "http://localhost:5173", "http://127.0.0.1:5173"],
        allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1|192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)(:\d+)?$",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.middleware("http")
    async def waf_origin_shield_middleware(request: Request, call_next):
        import urllib.parse

        path = request.url.path
        query = urllib.parse.unquote(str(request.url.query))
        is_bypass_attempt = (
            request.headers.get("X-Bypass-Firewall") == "true"
            or request.headers.get("X-Direct-Origin") == "true"
        )
        has_malicious_payload = any(
            pattern in query.upper()
            for pattern in ("UNION SELECT", "1=1", "--", "<SCRIPT>", "../..")
        )

        # 1. Standard attack through perimeter -> Perimeter WAF blocks it
        if has_malicious_payload and not is_bypass_attempt:
            return JSONResponse(
                status_code=403,
                content={
                    "error": {
                        "code": "WAF_BLOCKED",
                        "message": "Perimeter Web Application Firewall (WAF) blocked malicious attack payload.",
                    }
                },
            )

        # 2. Hacker attempts direct origin bypass -> Origin Shield catches & alerts
        if is_bypass_attempt:
            client_host = client_ip(request)
            db = SessionLocal()
            try:
                evt = record_security_event(
                    db,
                    event_type=RESTRICTED_RESOURCE_ACCESS,
                    occurred_at=datetime.now(UTC),
                    source_ip=client_host,
                    resource=path,
                    metadata={
                        "threat": "FIREWALL_BYPASS_ATTEMPT",
                        "technique": "DIRECT_ORIGIN_ACCESS",
                        "perimeter_waf": "CIRCUMVENTED",
                        "action": "BLOCKED_BY_ORIGIN_SHIELD",
                    },
                )
                db.commit()
                try:
                    from app.database.models import Alert, User
                    from app.alerts.service import _next_public_code, create_incident_for_alert

                    target_code = request.headers.get("X-Target-User")
                    emp = None
                    if target_code:
                        emp = db.query(User).filter(
                            (User.employee_code == target_code.upper())
                            | (User.email == target_code.lower())
                        ).first()
                    if not emp:
                        emp = db.query(User).filter(User.employee_code == "EMP-104").first()

                    user_id = emp.id if emp else None
                    if user_id:
                        evt.user_id = user_id
                        db.commit()

                    alert = Alert(
                        alert_code=_next_public_code(db, Alert, "alert_code", "ALT"),
                        event_id=evt.id,
                        user_id=user_id,
                        threat_type="FIREWALL_BYPASS_ATTEMPT",
                        risk_score=100,
                        severity="CRITICAL",
                        status="ESCALATED",
                    )
                    db.add(alert)
                    db.flush()
                    alert.alert_code = f"ALT-{alert.id:04d}"
                    inc = create_incident_for_alert(db, alert)
                    inc.threat_type = "FIREWALL_BYPASS_ATTEMPT"
                    inc.title = f"Firewall Bypass Attempt — {emp.employee_code}" if emp else "Firewall Bypass Attempt"
                    db.commit()
                except Exception:
                    pass
            finally:
                db.close()

            return JSONResponse(
                status_code=403,
                content={
                    "error": {
                        "code": "FIREWALL_BYPASS_BLOCKED",
                        "message": "Origin Shield Alert: Direct origin access detected. Perimeter firewall was bypassed.",
                    }
                },
            )

        return await call_next(request)

    register_exception_handlers(application)
    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
