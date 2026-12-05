"""Traduce las excepciones del dominio a codigos HTTP."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.domain.exceptions import (
    AuthenticationError,
    BusinessRuleViolation,
    ConflictError,
    DomainError,
    NotFoundError,
    PermissionDeniedError,
)

_STATUS_BY_ERROR = {
    AuthenticationError: (401, "UNAUTHORIZED"),
    PermissionDeniedError: (403, "FORBIDDEN"),
    NotFoundError: (404, "NOT_FOUND"),
    ConflictError: (409, "CONFLICT"),
    BusinessRuleViolation: (422, "BUSINESS_RULE"),
}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def handle_domain_error(_: Request, exc: DomainError) -> JSONResponse:
        status, code = _STATUS_BY_ERROR.get(type(exc), (400, "BAD_REQUEST"))
        headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None
        return JSONResponse(
            status_code=status, content={"error": code, "detail": exc.message}, headers=headers
        )
