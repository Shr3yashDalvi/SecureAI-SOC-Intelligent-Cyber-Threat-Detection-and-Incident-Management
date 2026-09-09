from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, require_authenticated_user
from app.database.event_types import (
    ADMIN_ACCESS_ATTEMPT,
    FILE_DOWNLOAD,
    FILE_VIEW,
    LOGIN_FAILED,
    LOGIN_SUCCESS,
    LOGOUT,
    RESTRICTED_RESOURCE_ACCESS,
    SENSITIVE_FILE_ACCESS,
)
from app.database.models import SecurityEvent
from app.database.session import get_db
from app.portal.schemas import ActivityItem, PortalProfile
from app.services import auth as auth_service

router = APIRouter(prefix="/portal", tags=["portal"])

EMPLOYEE_ACTIVITY_TYPES = {
    LOGIN_SUCCESS,
    LOGIN_FAILED,
    LOGOUT,
    FILE_VIEW,
    FILE_DOWNLOAD,
    SENSITIVE_FILE_ACCESS,
    RESTRICTED_RESOURCE_ACCESS,
    ADMIN_ACCESS_ATTEMPT,
}


@router.get("/me", response_model=PortalProfile)
def portal_me(auth: AuthContext = Depends(require_authenticated_user)) -> PortalProfile:
    data = auth_service.user_public_dict(auth.user)
    return PortalProfile.model_validate(data)


@router.get("/activity", response_model=list[ActivityItem])
def portal_activity(
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> list[ActivityItem]:
    rows = (
        db.query(SecurityEvent)
        .filter(
            SecurityEvent.user_id == auth.user.id,
            SecurityEvent.event_type.in_(EMPLOYEE_ACTIVITY_TYPES),
        )
        .order_by(SecurityEvent.occurred_at.desc())
        .limit(limit)
        .all()
    )
    return [
        ActivityItem(
            event_id=row.event_id,
            event_type=row.event_type,
            occurred_at=row.occurred_at,
            resource=row.resource,
            metadata=row.event_metadata or {},
        )
        for row in rows
    ]
