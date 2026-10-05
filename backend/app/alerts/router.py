from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.alerts.schemas import AlertDetail, AlertStatusUpdate, AlertSummary
from app.alerts.service import (
    acknowledge_alert,
    get_alert,
    serialize_alert,
    update_alert_status,
)
from app.auth.deps import AuthContext, client_ip, require_alert_reader, require_security_analyst
from app.database.models import Alert
from app.database.session import get_db

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertSummary])
def list_alerts(
    status: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    threat_type: str | None = Query(default=None),
    user_id: int | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_alert_reader),
) -> list[dict]:
    query = db.query(Alert)
    if status:
        query = query.filter(Alert.status == status.upper())
    if severity:
        query = query.filter(Alert.severity == severity.upper())
    if threat_type:
        query = query.filter(Alert.threat_type == threat_type)
    if user_id is not None:
        query = query.filter(Alert.user_id == user_id)
    rows = query.order_by(Alert.created_at.desc(), Alert.id.desc()).limit(limit).all()
    return [serialize_alert(db, row) for row in rows]


@router.get("/{alert_id}", response_model=AlertDetail)
def read_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_alert_reader),
) -> dict:
    return serialize_alert(db, get_alert(db, alert_id), detail=True)


@router.post("/{alert_id}/acknowledge", response_model=AlertDetail)
def acknowledge(
    alert_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> dict:
    alert = acknowledge_alert(
        db,
        get_alert(db, alert_id),
        actor_id=auth.user.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(alert)
    return serialize_alert(db, alert, detail=True)


@router.patch("/{alert_id}", response_model=AlertDetail)
def patch_alert(
    alert_id: int,
    body: AlertStatusUpdate,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> dict:
    alert = update_alert_status(
        db,
        get_alert(db, alert_id),
        body.status,
        actor_id=auth.user.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(alert)
    return serialize_alert(db, alert, detail=True)
