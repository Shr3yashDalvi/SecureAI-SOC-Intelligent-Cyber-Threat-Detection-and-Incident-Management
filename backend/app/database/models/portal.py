from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym

from app.database.base import Base


class CompanyFile(Base):
    """Portal file metadata. ``classification`` holds PUBLIC/INTERNAL/CONFIDENTIAL/RESTRICTED.

    Research synonym: ``sensitivity`` → ``classification``, ``uploaded_by`` → ``created_by``.
    """

    __tablename__ = "company_files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(512), nullable=True)
    storage_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    classification: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    byte_size: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    sensitivity = synonym("classification")
    uploaded_by = synonym("created_by")

    permissions = relationship(
        "FilePermission",
        back_populates="file",
        cascade="all, delete-orphan",
    )


class FilePermission(Base):
    __tablename__ = "file_permissions"
    __table_args__ = (
        UniqueConstraint("file_id", "user_id", name="uq_file_permissions_file_user"),
        UniqueConstraint("file_id", "role_id", name="uq_file_permissions_file_role"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    file_id: Mapped[int] = mapped_column(ForeignKey("company_files.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    role_id: Mapped[int | None] = mapped_column(ForeignKey("roles.id", ondelete="CASCADE"), nullable=True)
    can_view: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    can_download: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    file = relationship("CompanyFile", back_populates="permissions")
