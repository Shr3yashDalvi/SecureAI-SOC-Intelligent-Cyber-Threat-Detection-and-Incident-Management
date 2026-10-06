from fastapi import APIRouter

from app.admin.router import router as admin_router
from app.alerts.router import router as alerts_router
from app.audit.router import router as audit_router
from app.auth.router import router as auth_router
from app.dashboard.router import router as dashboard_router
from app.files.router import router as files_router
from app.health.router import router as health_router
from app.incidents.router import router as incidents_router
from app.ml.router import router as ml_router
from app.portal.router import router as portal_router
from app.security.router import router as security_router
from app.users.router import router as users_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(dashboard_router)
api_router.include_router(users_router)
api_router.include_router(admin_router)
api_router.include_router(files_router)
api_router.include_router(portal_router)
api_router.include_router(security_router)
api_router.include_router(alerts_router)
api_router.include_router(incidents_router)
api_router.include_router(audit_router)
api_router.include_router(ml_router)
