"""Company file access control and security-event generation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from fastapi import Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.auth.deps import AuthContext, client_ip
from app.core.config import Settings, get_settings
from app.core.exceptions import forbidden, not_found
from app.database.event_types import (
    FILE_DOWNLOAD,
    FILE_VIEW,
    RESTRICTED_RESOURCE_ACCESS,
    SENSITIVE_FILE_ACCESS,
)
from app.database.models import CompanyFile, FilePermission, Role
from app.services.audit import write_audit_log
from app.services.events import record_security_event

PUBLIC = "PUBLIC"
INTERNAL = "INTERNAL"
CONFIDENTIAL = "CONFIDENTIAL"
RESTRICTED = "RESTRICTED"
SENSITIVE_LEVELS = {CONFIDENTIAL, RESTRICTED}
PORTAL_ROLES = {"EMPLOYEE", "SECURITY_ANALYST", "ADMIN"}
INTERNAL_ROLES = {"EMPLOYEE", "SECURITY_ANALYST", "ADMIN", "AUDITOR"}


@dataclass
class AccessDecision:
    can_view: bool
    can_download: bool
    reason: str


def demo_storage_root(settings: Settings | None = None) -> Path:
    cfg = settings or get_settings()
    root = Path(cfg.demo_storage_dir)
    if not root.is_absolute():
        # backend/demo_storage relative to backend package root (…/backend)
        root = Path(__file__).resolve().parents[2] / root
    root.mkdir(parents=True, exist_ok=True)
    return root.resolve()


def resolve_safe_file_path(storage_path: str, settings: Settings | None = None) -> Path:
    """Resolve a DB storage_path under demo storage. Rejects path traversal."""
    root = demo_storage_root(settings)
    candidate = Path(storage_path)
    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        resolved = (root / candidate).resolve()
    if not str(resolved).startswith(str(root)):
        forbidden("INVALID_STORAGE_PATH", "File path is outside the demo storage directory.")
    return resolved


def _explicit_permission(
    db: Session,
    file_row: CompanyFile,
    user_id: int,
    role_code: str,
) -> FilePermission | None:
    role = db.query(Role).filter(Role.code == role_code).one_or_none()
    role_id = role.id if role else None
    for perm in file_row.permissions:
        if perm.user_id == user_id:
            return perm
        if role_id is not None and perm.role_id == role_id:
            return perm
    return None


def evaluate_access(db: Session, file_row: CompanyFile, auth: AuthContext) -> AccessDecision:
    level = file_row.classification
    explicit = _explicit_permission(db, file_row, auth.user.id, auth.role)

    if auth.role == "ADMIN":
        return AccessDecision(True, True, "admin")

    if explicit is not None:
        return AccessDecision(explicit.can_view, explicit.can_download, "explicit_permission")

    if level == PUBLIC:
        if auth.role in PORTAL_ROLES or auth.role == "AUDITOR":
            return AccessDecision(True, True, "public")
        return AccessDecision(False, False, "role_denied")

    if level == INTERNAL:
        if auth.role in INTERNAL_ROLES:
            return AccessDecision(True, True, "internal_role")
        return AccessDecision(False, False, "role_denied")

    # CONFIDENTIAL / RESTRICTED require explicit permission (or admin above).
    return AccessDecision(False, False, "requires_explicit_permission")


def _file_meta(file_row: CompanyFile) -> dict:
    return {
        "file_id": file_row.id,
        "file_name": file_row.name,
        "sensitivity": file_row.classification,
        "classification": file_row.classification,
    }


def _request_context(request: Request) -> tuple[str, str | None]:
    device_id = request.headers.get("X-Device-Id")
    return client_ip(request), device_id


def list_files_for_user(db: Session, auth: AuthContext) -> list[tuple[CompanyFile, AccessDecision]]:
    if auth.role not in PORTAL_ROLES and auth.role != "AUDITOR":
        forbidden("FORBIDDEN", "Portal file access is not available for this role.")

    rows = (
        db.query(CompanyFile)
        .options(joinedload(CompanyFile.permissions))
        .order_by(CompanyFile.id.asc())
        .all()
    )
    # Portal UX lists all files with access flags so restricted attempts can be demonstrated.
    # AUDITOR: Phase 1 denies file download portal — show PUBLIC only as viewable metadata.
    results: list[tuple[CompanyFile, AccessDecision]] = []
    for row in rows:
        decision = evaluate_access(db, row, auth)
        if auth.role == "AUDITOR" and row.classification != PUBLIC:
            decision = AccessDecision(False, False, "auditor_limited")
        results.append((row, decision))
    return results


def get_file_or_404(db: Session, file_id: int) -> CompanyFile:
    row = (
        db.query(CompanyFile)
        .options(joinedload(CompanyFile.permissions))
        .filter(CompanyFile.id == file_id)
        .one_or_none()
    )
    if row is None:
        not_found("FILE_NOT_FOUND", "File not found.")
    assert row is not None
    return row


def deny_file_access(
    db: Session,
    *,
    auth: AuthContext,
    file_row: CompanyFile,
    request: Request,
    action: str,
) -> None:
    now = datetime.now(UTC)
    source_ip, device_id = _request_context(request)
    meta = {
        **_file_meta(file_row),
        "actual_role": auth.role,
        "action": action,
        "permission_granted": False,
    }
    if file_row.classification == RESTRICTED:
        meta["required_permission"] = "restricted_file_access"
        record_security_event(
            db,
            event_type=RESTRICTED_RESOURCE_ACCESS,
            occurred_at=now,
            source_ip=source_ip,
            user_id=auth.user.id,
            device_id=device_id,
            resource=f"/api/v1/files/{file_row.id}",
            metadata=meta,
        )
    else:
        # CONFIDENTIAL (or other sensitive without restricted label)
        meta["required_permission"] = "confidential_file_access"
        record_security_event(
            db,
            event_type=SENSITIVE_FILE_ACCESS,
            occurred_at=now,
            source_ip=source_ip,
            user_id=auth.user.id,
            device_id=device_id,
            resource=f"/api/v1/files/{file_row.id}",
            metadata=meta,
        )
    db.commit()
    forbidden("FILE_ACCESS_DENIED", "You do not have permission to access this file.")


def view_file(
    db: Session,
    *,
    auth: AuthContext,
    file_id: int,
    request: Request,
) -> tuple[CompanyFile, AccessDecision]:
    file_row = get_file_or_404(db, file_id)
    decision = evaluate_access(db, file_row, auth)
    if not decision.can_view:
        deny_file_access(db, auth=auth, file_row=file_row, request=request, action="view")

    now = datetime.now(UTC)
    source_ip, device_id = _request_context(request)
    parent = record_security_event(
        db,
        event_type=FILE_VIEW,
        occurred_at=now,
        source_ip=source_ip,
        user_id=auth.user.id,
        device_id=device_id,
        resource=f"/api/v1/files/{file_row.id}",
        metadata=_file_meta(file_row),
        session_id=auth.session_id,
    )
    if file_row.classification in SENSITIVE_LEVELS:
        record_security_event(
            db,
            event_type=SENSITIVE_FILE_ACCESS,
            occurred_at=now,
            source_ip=source_ip,
            user_id=auth.user.id,
            device_id=device_id,
            resource=f"/api/v1/files/{file_row.id}",
            parent_event_id=parent.event_id,
            metadata={
                **_file_meta(file_row),
                "permission_granted": True,
                "actual_role": auth.role,
            },
            session_id=auth.session_id,
        )
    db.commit()
    return file_row, decision


def download_file(
    db: Session,
    *,
    auth: AuthContext,
    file_id: int,
    request: Request,
) -> FileResponse:
    file_row = get_file_or_404(db, file_id)
    decision = evaluate_access(db, file_row, auth)
    if not decision.can_download:
        deny_file_access(db, auth=auth, file_row=file_row, request=request, action="download")

    path = resolve_safe_file_path(file_row.storage_path)
    if not path.is_file():
        not_found("FILE_CONTENT_MISSING", "File content is not available.")

    now = datetime.now(UTC)
    source_ip, device_id = _request_context(request)
    meta = {
        **_file_meta(file_row),
        "file_size_bytes": file_row.byte_size or path.stat().st_size,
        "bytes": file_row.byte_size or path.stat().st_size,
    }
    parent = record_security_event(
        db,
        event_type=FILE_DOWNLOAD,
        occurred_at=now,
        source_ip=source_ip,
        user_id=auth.user.id,
        device_id=device_id,
        resource=f"/api/v1/files/{file_row.id}/download",
        metadata=meta,
        session_id=auth.session_id,
    )
    if file_row.classification in SENSITIVE_LEVELS:
        record_security_event(
            db,
            event_type=SENSITIVE_FILE_ACCESS,
            occurred_at=now,
            source_ip=source_ip,
            user_id=auth.user.id,
            device_id=device_id,
            resource=f"/api/v1/files/{file_row.id}/download",
            parent_event_id=parent.event_id,
            metadata={
                **_file_meta(file_row),
                "permission_granted": True,
                "actual_role": auth.role,
            },
            session_id=auth.session_id,
        )
    db.commit()

    return FileResponse(
        path=path,
        filename=file_row.name,
        media_type="application/octet-stream",
    )


def create_file_metadata(
    db: Session,
    *,
    auth: AuthContext,
    name: str,
    description: str | None,
    classification: str,
    relative_storage_name: str | None = None,
    content: bytes | None = None,
) -> CompanyFile:
    if classification not in {PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED}:
        forbidden("INVALID_CLASSIFICATION", "Unsupported file sensitivity.")

    root = demo_storage_root()
    safe_name = Path(relative_storage_name or name).name
    if not safe_name or safe_name in {".", ".."}:
        forbidden("INVALID_STORAGE_PATH", "Invalid storage file name.")
    path = (root / safe_name).resolve()
    if not str(path).startswith(str(root)):
        forbidden("INVALID_STORAGE_PATH", "File path is outside the demo storage directory.")

    payload = content if content is not None else f"SecureAI SOC demo placeholder for {name}\n".encode("utf-8")
    path.write_bytes(payload)

    row = CompanyFile(
        name=name,
        description=description,
        storage_path=safe_name,
        classification=classification,
        byte_size=len(payload),
        created_by=auth.user.id,
    )
    db.add(row)
    db.flush()
    write_audit_log(
        db,
        action="FILE_CREATED",
        resource_type="company_file",
        resource_id=str(row.id),
        actor_id=auth.user.id,
        new_value={"name": name, "sensitivity": classification},
    )
    db.commit()
    db.refresh(row)
    return row


def update_file_metadata(
    db: Session,
    *,
    auth: AuthContext,
    file_id: int,
    name: str | None = None,
    description: str | None = None,
    classification: str | None = None,
) -> CompanyFile:
    row = get_file_or_404(db, file_id)
    old = {"name": row.name, "description": row.description, "sensitivity": row.classification}
    if name is not None:
        row.name = name
    if description is not None:
        row.description = description
    if classification is not None:
        if classification not in {PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED}:
            forbidden("INVALID_CLASSIFICATION", "Unsupported file sensitivity.")
        row.classification = classification
    write_audit_log(
        db,
        action="FILE_UPDATED",
        resource_type="company_file",
        resource_id=str(row.id),
        actor_id=auth.user.id,
        old_value=old,
        new_value={"name": row.name, "description": row.description, "sensitivity": row.classification},
    )
    db.commit()
    db.refresh(row)
    return row
