"""The join rate limit (`movie-night-rooms` 2.9, design 3.3, D-35 step 0, D-87).

FastAPI rejects a malformed body before the endpoint runs, and broken JSON even before
dependencies run. A dependency therefore cannot put the rate limit first, and could not count
those 400 answers. This route class wraps the whole handler, including FastAPI's own parsing:

1. `try_begin` checks the Client and counts the attempt in one step. A blocked Client gets 429
   before the body is read, and nothing is recorded, so a 429 never extends the block.
2. The attempt stays counted when it ends with status 400 or higher, whether as a response or
   as an error (invalid body, `AppError`). A status below 400 cancels its own entry.
3. Any other exception is a bug, not a failed attempt. It cancels the entry, as sign-in does
   (D-65), and the error handler answers 500.

The Client is `request.client.host`. uvicorn's proxy-header handling already replaces it with
the real address behind nginx (D-63, D-38), so `X-Forwarded-For` is never read here.
"""

from collections.abc import Callable, Coroutine
from typing import Any

from fastapi import Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.errors import AppError
from app.core.rate_limit import SlidingWindowLimiter

_UNKNOWN_CLIENT = "unknown"


def client_key(request: Request) -> str:
    return request.client.host if request.client is not None else _UNKNOWN_CLIENT


class JoinRateLimitedRoute(APIRoute):
    def get_route_handler(self) -> Callable[[Request], Coroutine[Any, Any, Response]]:
        original = super().get_route_handler()

        async def rate_limited(request: Request) -> Response:
            limiter: SlidingWindowLimiter = request.app.state.join_limiter
            ticket = limiter.try_begin(client_key(request))
            if ticket is None:
                raise AppError(
                    429, "TOO_MANY_ATTEMPTS", "Too many attempts. Please try again later."
                )
            try:
                response = await original(request)
            except AppError, RequestValidationError, StarletteHTTPException:
                raise  # a failed attempt: the entry stays
            except BaseException:
                limiter.cancel(ticket)  # an unexpected error is not the Client's failure
                raise
            if response.status_code < 400:
                limiter.cancel(ticket)
            return response

        return rate_limited
