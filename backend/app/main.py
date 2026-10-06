from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.ml.registry import get_model_registry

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
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)
    application.include_router(api_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
