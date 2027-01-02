"""Create and join a Room (`movie-night-rooms` design 3.2).

Routers validate input and delegate. Request models reject unknown fields. The Guest token
goes only into the cookie, never into a body (`security-privacy.md`).
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from app.api.auth import ActorDep, SettingsDep
from app.api.join_rate_limit import JoinRateLimitedRoute
from app.core.auth import require_registered_user, set_guest_cookie
from app.services.guest_identity import GUEST_COOKIE_MAX_AGE_SECONDS
from app.services.room_service import GUEST_NOTICE, RoomService

router = APIRouter(prefix="/api/rooms")


class CreateRoomIn(BaseModel):
    """No fields. Any field in the request is refused (1.6)."""

    model_config = ConfigDict(extra="forbid")


class CreatedRoomOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str
    participant_id: int


class JoinIn(BaseModel):
    """`display_name` is typed `Any` on purpose: a Registered User's account name is used and
    any given name, even an invalid one, is ignored. `RoomService` checks the name of a Guest
    (2.8). The schema still documents it as an optional string."""

    model_config = ConfigDict(extra="forbid")
    display_name: Any = Field(
        default=None,
        description="A Guest's display name, 1 to 40 characters. Ignored for a Registered User.",
        json_schema_extra={"anyOf": [{"type": "string"}, {"type": "null"}]},
    )


class JoinOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str
    participant_id: int
    display_name: str
    is_host: bool
    is_guest: bool
    guest_notice: str | None  # 2.3: set for every Guest, null for a Registered User


def get_room_service(request: Request) -> RoomService:
    service: RoomService = request.app.state.room_service
    return service


RoomServiceDep = Annotated[RoomService, Depends(get_room_service)]


@router.post("", status_code=201)
def create_room(
    actor: ActorDep, service: RoomServiceDep, body: CreateRoomIn | None = None
) -> CreatedRoomOut:
    # The body is validated before this line runs, so an unknown field gets 400 before 401 or
    # 403 (D-35 steps 1 to 3).
    user = require_registered_user(actor, "GUEST_CANNOT_CREATE_ROOM")
    created = service.create_room(user.user_id)
    return CreatedRoomOut(code=created.code, participant_id=created.participant_id)


def join_room(
    code: str,
    actor: ActorDep,
    service: RoomServiceDep,
    settings: SettingsDep,
    response: Response,
    body: JoinIn | None = None,
) -> JoinOut:
    result = service.join(code, actor, body.display_name if body is not None else None)
    response.status_code = 201 if result.created else 200
    if result.guest_token is not None:
        set_guest_cookie(
            response,
            result.code,
            result.guest_token,
            max_age_seconds=GUEST_COOKIE_MAX_AGE_SECONDS,
            secure=settings.cookie_secure,
        )
    return JoinOut(
        code=result.code,
        participant_id=result.participant_id,
        display_name=result.display_name,
        is_host=result.is_host,
        is_guest=result.is_guest,
        guest_notice=GUEST_NOTICE if result.is_guest else None,
    )


# `route_class_override` puts the rate limit around FastAPI's own body parsing.
router.add_api_route(
    "/{code}/participants",
    join_room,
    methods=["POST"],
    status_code=201,
    response_model=JoinOut,
    responses={200: {"model": JoinOut, "description": "The existing participation."}},
    route_class_override=JoinRateLimitedRoute,
)
