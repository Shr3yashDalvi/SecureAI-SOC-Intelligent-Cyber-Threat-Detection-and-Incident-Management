from typing import Any, NoReturn

from fastapi import HTTPException, status


def api_error(status_code: int, code: str, message: str) -> NoReturn:
    raise HTTPException(
        status_code=status_code,
        detail={"code": code, "message": message},
    )


def unauthorized(code: str, message: str) -> NoReturn:
    api_error(status.HTTP_401_UNAUTHORIZED, code, message)


def forbidden(code: str, message: str) -> NoReturn:
    api_error(status.HTTP_403_FORBIDDEN, code, message)


def conflict(code: str, message: str) -> NoReturn:
    api_error(status.HTTP_409_CONFLICT, code, message)


def not_found(code: str, message: str) -> NoReturn:
    api_error(status.HTTP_404_NOT_FOUND, code, message)
