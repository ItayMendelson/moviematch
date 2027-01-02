"""One error shape for every response: {"error": {"code": ..., "message": ...}} (`structure.md`).

Validation errors become 400 INVALID_INPUT (D-35 step 1). Messages name the failing field and
never repeat the submitted value. Unexpected exceptions become 500 INTERNAL_ERROR and are logged
with their type and path only, because exception texts can contain request data.
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

logger = logging.getLogger(__name__)

INTERNAL_ERROR_MESSAGE = "Something went wrong. Please try again."
_MAX_FIELD_NAME = 64
_LOCATION_PREFIXES = {"body", "query", "path", "header", "cookie"}


class AppError(Exception):
    """A failure with a defined status, error code and user-facing message."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message


def error_response(
    status: int, code: str, message: str, headers: dict[str, str] | None = None
) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message}},
        headers=headers,
    )


def install_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _handle_app_error)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _handle_validation_error)  # type: ignore[arg-type]
    app.add_exception_handler(StarletteHTTPException, _handle_http_error)  # type: ignore[arg-type]
    app.add_middleware(CatchUnexpectedErrors)


async def _handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    return error_response(exc.status, exc.code, exc.message)


async def _handle_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    return error_response(400, "INVALID_INPUT", validation_message(exc))


async def _handle_http_error(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    headers = dict(exc.headers) if exc.headers else None
    if exc.status_code == 404:
        return error_response(404, "NOT_FOUND", "Not found.", headers)
    if exc.status_code == 405:
        return error_response(
            405, "METHOD_NOT_ALLOWED", "This method is not allowed here.", headers
        )
    if exc.status_code < 500:
        return error_response(exc.status_code, "INVALID_INPUT", "Invalid request.", headers)
    return error_response(exc.status_code, "INTERNAL_ERROR", INTERNAL_ERROR_MESSAGE, headers)


def validation_message(exc: RequestValidationError) -> str:
    """Name the first failing field. The submitted value is never included."""
    errors = exc.errors()
    if not errors:
        return "Invalid request."
    first = errors[0]
    kind = first.get("type")
    if kind == "json_invalid":
        return "The request body is not valid JSON."
    parts = [str(p) for p in first.get("loc", ()) if p not in _LOCATION_PREFIXES]
    name = ".".join(parts)[:_MAX_FIELD_NAME]
    if not name:
        return "Invalid request."
    if kind == "extra_forbidden":
        return f"Unknown field '{name}'."
    if kind == "missing":
        return f"The field '{name}' is required."
    return f"Invalid value for field '{name}'."


class CatchUnexpectedErrors:
    """Turns any unhandled exception into 500 INTERNAL_ERROR.

    It sits inside Starlette's own server-error middleware, which would otherwise log the full
    traceback, including SQL parameters and other request data.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = False

        async def send_tracking(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, receive, send_tracking)
        except Exception as exc:
            logger.error(
                "Unhandled %s on %s %s", type(exc).__name__, scope.get("method"), scope.get("path")
            )
            if started:
                raise
            response = error_response(500, "INTERNAL_ERROR", INTERNAL_ERROR_MESSAGE)
            await response(scope, receive, send)
