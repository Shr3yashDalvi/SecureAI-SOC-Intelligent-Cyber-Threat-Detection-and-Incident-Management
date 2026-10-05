from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, require_any_role
from app.database.models import AuditLog
from app.database.session import get_db

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("")
def list_audit(
    actor_id: int | None = Query(default=None),
    action: str | None = Query(default=None),
    resource_type: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_any_role("ADMIN", "AUDITOR")),
) -> list[dict]:
    query = db.query(AuditLog)
    if actor_id is not None:
        query = query.filter(AuditLog.actor_id == actor_id)
    if action:
        query = query.filter(AuditLog.action == action)
    if resource_type:
        query = query.filter(AuditLog.resource_type == resource_type)
    rows = query.order_by(AuditLog.timestamp.desc(), AuditLog.id.desc()).limit(limit).all()
    return [
        {
            "id": row.id,
            "actor_id": row.actor_id,
            "action": row.action,
            "resource_type": row.resource_type,
            "resource_id": row.resource_id,
            "old_value": row.old_value,
            "new_value": row.new_value,
            "ip_address": row.ip_address,
            "timestamp": row.timestamp,
        }
        for row in rows
    ]
