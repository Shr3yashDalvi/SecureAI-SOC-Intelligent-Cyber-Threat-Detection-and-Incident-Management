from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.auth.deps import AuthContext, require_admin, require_authenticated_user
from app.database.session import get_db
from app.files import service as files_service
from app.files.schemas import FileCreateRequest, FileDetail, FileListItem, FileUpdateRequest

router = APIRouter(prefix="/files", tags=["files"])


def _to_list_item(row, decision) -> FileListItem:  # type: ignore[no-untyped-def]
    return FileListItem(
        id=row.id,
        name=row.name,
        description=row.description,
        sensitivity=row.classification,
        can_view=decision.can_view,
        can_download=decision.can_download,
        created_at=row.created_at,
    )


@router.get("", response_model=list[FileListItem])
def list_files(
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> list[FileListItem]:
    items = files_service.list_files_for_user(db, auth)
    return [_to_list_item(row, decision) for row, decision in items]


@router.post("", response_model=FileDetail, status_code=201)
def create_file(
    body: FileCreateRequest,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_admin),
) -> FileDetail:
    row = files_service.create_file_metadata(
        db,
        auth=auth,
        name=body.name,
        description=body.description,
        classification=body.sensitivity,
        relative_storage_name=body.storage_name,
    )
    decision = files_service.evaluate_access(db, row, auth)
    return FileDetail(
        **_to_list_item(row, decision).model_dump(),
        byte_size=row.byte_size,
    )


@router.get("/{file_id}", response_model=FileDetail)
def get_file(
    file_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
) -> FileDetail:
    row, decision = files_service.view_file(db, auth=auth, file_id=file_id, request=request)
    return FileDetail(
        **_to_list_item(row, decision).model_dump(),
        byte_size=row.byte_size,
    )


@router.patch("/{file_id}", response_model=FileDetail)
def patch_file(
    file_id: int,
    body: FileUpdateRequest,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_admin),
) -> FileDetail:
    row = files_service.update_file_metadata(
        db,
        auth=auth,
        file_id=file_id,
        name=body.name,
        description=body.description,
        classification=body.sensitivity,
    )
    decision = files_service.evaluate_access(db, row, auth)
    return FileDetail(
        **_to_list_item(row, decision).model_dump(),
        byte_size=row.byte_size,
    )


@router.get("/{file_id}/download")
def download_file(
    file_id: int,
    request: Request,
    db: Session = Depends(get_db),
    auth: AuthContext = Depends(require_authenticated_user),
):
    return files_service.download_file(db, auth=auth, file_id=file_id, request=request)
