from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session, joinedload

from app.auth.deps import AuthContext, client_ip, require_admin, require_authenticated_user
from app.core.exceptions import forbidden, not_found
from app.database.models import Role, User, UserRole
from app.database.session import get_db
from app.services import auth as auth_service
from app.services.audit import write_audit_log
from app.users.schemas import UserCreateRequest, UserPublic, UserUpdateRequest

router = APIRouter(prefix="/users", tags=["users"])


def _to_public(user: User) -> UserPublic:
    return UserPublic.model_validate(auth_service.user_public_dict(user))


@router.get("", response_model=list[UserPublic])
def list_users(
    limit: int = Query(default=200, ge=1, le=500),
    db: Session = Depends(get_db),
    _auth: AuthContext = Depends(require_admin),
) -> list[UserPublic]:
    users = (
        db.query(User)
        .options(joinedload(User.roles).joinedload(UserRole.role))
        .order_by(User.id.asc())
        .limit(limit)
        .all()
    )
    return [_to_public(user) for user in users]


@router.post("", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def create_user(
    body: UserCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_admin),
) -> UserPublic:
    user = auth_service.create_user_account(
        db,
        actor=auth.user,
        name=body.name,
        email=str(body.email),
        password=body.password,
        role_code=body.role,
        employee_code=body.employee_code,
        source_ip=client_ip(request),
    )
    return _to_public(user)


@router.get("/{user_id}", response_model=UserPublic)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> UserPublic:
    if auth.role != "ADMIN" and auth.user.id != user_id:
        forbidden("FORBIDDEN", "You do not have permission to view this user.")
    user = auth_service.load_user_by_id(db, user_id)
    if user is None:
        not_found("USER_NOT_FOUND", "User not found.")
    assert user is not None
    return _to_public(user)


@router.patch("/{user_id}", response_model=UserPublic)
def patch_user(
    user_id: int,
    body: UserUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> UserPublic:
    user = auth_service.load_user_by_id(db, user_id)
    if user is None:
        not_found("USER_NOT_FOUND", "User not found.")
    assert user is not None

    if auth.role != "ADMIN":
        if auth.user.id != user_id:
            forbidden("FORBIDDEN", "You do not have permission to update this user.")
        if body.is_active is not None or body.role is not None:
            forbidden("FORBIDDEN", "Only admins may change active status or role.")
        if body.name is not None:
            user.name = body.name
        db.commit()
        return _to_public(auth_service.load_user_by_id(db, user_id) or user)

    if body.name is not None:
        user.name = body.name
    if body.is_active is not None:
        user.is_active = body.is_active
    if body.role is not None:
        role = db.query(Role).filter(Role.code == body.role).one_or_none()
        if role is None:
            not_found("ROLE_INVALID", "Role does not exist.")
        assert role is not None
        old_role = auth_service.get_user_role_code(user)
        if user.roles:
            user.roles[0].role_id = role.id
        else:
            db.add(UserRole(user_id=user.id, role_id=role.id))
        write_audit_log(
            db,
            action="ROLE_CHANGED",
            resource_type="user",
            resource_id=str(user.id),
            actor_id=auth.user.id,
            ip_address=client_ip(request),
            old_value={"role": old_role},
            new_value={"role": body.role},
        )
        from datetime import UTC, datetime

        from app.database.event_types import ROLE_CHANGED
        from app.services.events import record_security_event

        record_security_event(
            db,
            event_type=ROLE_CHANGED,
            occurred_at=datetime.now(UTC),
            source_ip=client_ip(request),
            user_id=user.id,
            resource=f"/users/{user.id}",
            metadata={"old_role": old_role, "new_role": body.role, "actor_id": auth.user.id},
        )
    db.commit()
    refreshed = auth_service.load_user_by_id(db, user_id)
    assert refreshed is not None
    return _to_public(refreshed)


@router.post("/{user_id}/lock", response_model=UserPublic)
def lock_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_admin),
) -> UserPublic:
    target = auth_service.load_user_by_id(db, user_id)
    if target is None:
        not_found("USER_NOT_FOUND", "User not found.")
    assert target is not None
    locked = auth_service.admin_lock_user(
        db,
        actor=auth.user,
        target=target,
        source_ip=client_ip(request),
    )
    return _to_public(auth_service.load_user_by_id(db, locked.id) or locked)


@router.post("/{user_id}/unlock", response_model=UserPublic)
def unlock_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_admin),
) -> UserPublic:
    target = auth_service.load_user_by_id(db, user_id)
    if target is None:
        not_found("USER_NOT_FOUND", "User not found.")
    assert target is not None
    unlocked = auth_service.admin_unlock_user(
        db,
        actor=auth.user,
        target=target,
        source_ip=client_ip(request),
    )
    return _to_public(auth_service.load_user_by_id(db, unlocked.id) or unlocked)
