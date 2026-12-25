"""Application exception types."""

from fastapi import Request
from fastapi.responses import JSONResponse


class ApplicationError(Exception):
    """Safe application-level error."""

    def __init__(self, code: str, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


async def application_error_handler(request: Request, exc: Exception) -> JSONResponse:
    del request
    if isinstance(exc, ApplicationError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "An unexpected error occurred"}},
    )
