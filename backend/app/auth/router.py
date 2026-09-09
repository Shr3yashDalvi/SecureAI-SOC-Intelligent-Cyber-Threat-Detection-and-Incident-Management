from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, client_ip, require_authenticated_user
from app.auth.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    TokenResponse,
    UserPublic,
)
from app.database.session import get_db
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(
    body: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    result = auth_service.authenticate_login(
        db,
        email=str(body.email),
        password=body.password,
        source_ip=client_ip(request),
        device_id=body.device_id,
        city=body.city,
        country=body.country,
        location=body.location,
    )
    return TokenResponse.model_validate(result)


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    body: RefreshRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> TokenResponse:
    result = auth_service.refresh_session(
        db,
        refresh_token=body.refresh_token,
        source_ip=client_ip(request),
    )
    return TokenResponse.model_validate(result)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    request: Request,
    body: LogoutRequest | None = None,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> Response:
    payload = body or LogoutRequest()
    auth_service.logout_session(
        db,
        user=auth.user,
        refresh_token=payload.refresh_token,
        session_id=auth.session_id,
        source_ip=client_ip(request),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
def logout_all(
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> Response:
    auth_service.logout_all_sessions(
        db,
        user=auth.user,
        source_ip=client_ip(request),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    body: ChangePasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> Response:
    auth_service.change_password(
        db,
        user=auth.user,
        current_password=body.current_password,
        new_password=body.new_password,
        source_ip=client_ip(request),
        current_session_id=auth.session_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserPublic)
def me(auth: AuthContext = Depends(require_authenticated_user)) -> UserPublic:
    return UserPublic.model_validate(auth_service.user_public_dict(auth.user))
