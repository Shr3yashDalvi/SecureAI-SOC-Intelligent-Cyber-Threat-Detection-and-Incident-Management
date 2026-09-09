from fastapi import APIRouter, Depends

from app.auth.deps import AuthContext, require_admin_or_record_attempt

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/probe")
def admin_probe(
    auth: AuthContext = Depends(require_admin_or_record_attempt),
) -> dict[str, str]:
    """Development/test ADMIN-only endpoint for RBAC 403 checks."""
    return {"status": "ok", "role": auth.role}
