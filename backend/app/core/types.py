"""Shared Pydantic fields that allow academic demo domains such as demo.local."""

from __future__ import annotations

import re

from pydantic import AfterValidator
from typing_extensions import Annotated

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _validate_email(value: str) -> str:
    cleaned = value.strip().lower()
    if not _EMAIL_RE.match(cleaned) or len(cleaned) > 255:
        raise ValueError("value is not a valid email address")
    return cleaned


EmailAddress = Annotated[str, AfterValidator(_validate_email)]
