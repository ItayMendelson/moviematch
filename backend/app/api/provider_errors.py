"""One handler that maps `ProviderUnavailable` to 503 PROVIDER_UNAVAILABLE.

`taste-profile-and-recommendations` 10.2, `movie-night-rooms` 6.1. The exception text is
never sent to the client.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.errors import error_response
from app.providers.base import ProviderUnavailable

PROVIDER_UNAVAILABLE_MESSAGE = "Movie data is temporarily unavailable. Please try again."


def install_provider_error_handler(app: FastAPI) -> None:
    app.add_exception_handler(ProviderUnavailable, _handle_provider_unavailable)  # type: ignore[arg-type]


async def _handle_provider_unavailable(
    _request: Request, _exc: ProviderUnavailable
) -> JSONResponse:
    return error_response(503, "PROVIDER_UNAVAILABLE", PROVIDER_UNAVAILABLE_MESSAGE)
