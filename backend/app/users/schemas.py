from pydantic import BaseModel, Field

from app.core.types import EmailAddress


class UserCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailAddress
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(min_length=1, max_length=64)
    employee_code: str = Field(min_length=1, max_length=64)


class UserUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    is_active: bool | None = None
    role: str | None = Field(default=None, min_length=1, max_length=64)


class UserPublic(BaseModel):
    id: int
    employee_code: str
    name: str
    email: EmailAddress
    role: str | None
    is_active: bool
    is_locked: bool
