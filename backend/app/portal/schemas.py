from datetime import datetime
from typing import Any

from pydantic import BaseModel


class PortalProfile(BaseModel):
    id: int
    employee_code: str
    name: str
    email: str
    role: str | None
    is_active: bool


class ActivityItem(BaseModel):
    event_id: str
    event_type: str
    occurred_at: datetime
    resource: str | None = None
    metadata: dict[str, Any] = {}
