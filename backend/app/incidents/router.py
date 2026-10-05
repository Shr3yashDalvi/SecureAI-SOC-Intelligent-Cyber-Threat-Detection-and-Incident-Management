from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, client_ip, require_incident_reader, require_security_analyst
from app.database.models import Incident
from app.database.session import get_db
from app.incidents.schemas import (
    IncidentActionOut,
    IncidentActionRequest,
    IncidentAssignRequest,
    IncidentDetail,
    IncidentNoteOut,
    IncidentNoteRequest,
    IncidentStatusRequest,
    IncidentSummary,
)
from app.incidents.service import (
    add_note,
    assign_incident,
    change_status,
    get_incident,
    record_action,
    serialize_incident,
)

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("", response_model=list[IncidentSummary])
def list_incidents(
    status: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    assigned_to: int | None = Query(default=None),
    threat_type: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_incident_reader),
) -> list[dict]:
    query = db.query(Incident)
    if status:
        query = query.filter(Incident.status == status.upper())
    if severity:
        query = query.filter(Incident.severity == severity.upper())
    if assigned_to is not None:
        query = query.filter(Incident.assigned_to == assigned_to)
    if threat_type:
        query = query.filter(Incident.threat_type == threat_type)
    rows = (
        query.order_by(Incident.risk_score.desc(), Incident.created_at.desc(), Incident.id.desc())
        .limit(limit)
        .all()
    )
    return [serialize_incident(db, row) for row in rows]


@router.get("/{incident_id}", response_model=IncidentDetail)
def read_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_incident_reader),
) -> dict:
    return serialize_incident(db, get_incident(db, incident_id), detail=True)


@router.post("/{incident_id}/assign", response_model=IncidentDetail)
def assign(
    incident_id: int,
    body: IncidentAssignRequest,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> dict:
    incident = assign_incident(
        db,
        get_incident(db, incident_id),
        assigned_to=body.assigned_to,
        actor_id=auth.user.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(incident)
    return serialize_incident(db, incident, detail=True)


@router.post("/{incident_id}/notes", response_model=IncidentNoteOut)
def create_note(
    incident_id: int,
    body: IncidentNoteRequest,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> IncidentNoteOut:
    note = add_note(
        db,
        get_incident(db, incident_id),
        body=body.body,
        author_id=auth.user.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(note)
    return note


@router.post("/{incident_id}/actions", response_model=IncidentActionOut)
def create_action(
    incident_id: int,
    body: IncidentActionRequest,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> IncidentActionOut:
    action = record_action(
        db,
        get_incident(db, incident_id),
        action_type=body.action_type,
        recommended_by=auth.user.id,
        actor_role=auth.role,
        details=body.details,
        approve=body.approve,
        simulate=body.simulate,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(action)
    return action


@router.post("/{incident_id}/status", response_model=IncidentDetail)
@router.patch("/{incident_id}/status", response_model=IncidentDetail)
def update_status(
    incident_id: int,
    body: IncidentStatusRequest,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> dict:
    incident = change_status(
        db,
        get_incident(db, incident_id),
        body.status,
        actor_id=auth.user.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(incident)
    return serialize_incident(db, incident, detail=True)


@router.post("/{incident_id}/resolve", response_model=IncidentDetail)
def resolve_incident(
    incident_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> dict:
    incident = change_status(
        db,
        get_incident(db, incident_id),
        "RESOLVED",
        actor_id=auth.user.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(incident)
    return serialize_incident(db, incident, detail=True)


@router.post("/{incident_id}/false-positive", response_model=IncidentDetail)
def mark_false_positive(
    incident_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_security_analyst),
) -> dict:
    incident = change_status(
        db,
        get_incident(db, incident_id),
        "FALSE_POSITIVE",
        actor_id=auth.user.id,
        ip_address=client_ip(request),
    )
    db.commit()
    db.refresh(incident)
    return serialize_incident(db, incident, detail=True)
