"""The check on access for expired Rooms (`movie-night-rooms` 5.1, 5.4; D-68).

`RoomGuard` only reads. When it finds an expired Room it raises `RoomExpiredError`, the same
404 ROOM_NOT_FOUND as for a malformed or unknown code. This one handler then deletes the Room in
its own write transaction, after the request's transaction has ended (a delete in that
transaction would be rolled back with the 404, D-86 (3)), and gives the identical answer.

Every Room endpoint that calls the guard gets this without extra code. If deleting fails, the
answer is still the 404 and the cleanup loop deletes the Room later. The log holds only the
exception type, never the Room Code.

The handler is a plain function, so Starlette runs it in the thread pool (D-59).
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.errors import error_response
from app.services.room_expiry import RoomExpiry
from app.services.room_guard import RoomExpiredError

logger = logging.getLogger(__name__)


def install_expired_room_handler(app: FastAPI) -> None:
    app.add_exception_handler(RoomExpiredError, _handle_expired_room)  # type: ignore[arg-type]


def _handle_expired_room(request: Request, exc: RoomExpiredError) -> JSONResponse:
    expiry: RoomExpiry = request.app.state.room_expiry
    try:
        expiry.delete_if_expired(exc.room_id)
    except Exception as error:  # the answer must stay the 404 (5.4)
        logger.warning("Deleting an expired Room on access failed: %s", type(error).__name__)
    return error_response(exc.status, exc.code, exc.message)
