from fastapi import APIRouter

from app.admin.router import router as admin_router
from app.auth.router import router as auth_router
from app.files.router import router as files_router
from app.health.router import router as health_router
from app.portal.router import router as portal_router
from app.security.router import router as security_router
from app.users.router import router as users_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(admin_router)
api_router.include_router(files_router)
api_router.include_router(portal_router)
api_router.include_router(security_router)
