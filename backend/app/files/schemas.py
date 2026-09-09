from datetime import datetime

from pydantic import BaseModel, Field


class FileListItem(BaseModel):
    id: int
    name: str
    description: str | None = None
    sensitivity: str
    can_view: bool
    can_download: bool
    created_at: datetime


class FileDetail(FileListItem):
    byte_size: int


class FileCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=512)
    sensitivity: str = Field(min_length=1, max_length=32)
    storage_name: str | None = Field(default=None, max_length=255)


class FileUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=512)
    sensitivity: str | None = Field(default=None, min_length=1, max_length=32)
