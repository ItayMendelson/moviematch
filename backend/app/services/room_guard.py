"""RoomGuard: precedence steps 2 and 4 to 8 for every Room endpoint (`structure.md`, D-35, D-86).

The guard only reads. It never opens, commits or rolls back a transaction and never writes, so
the caller decides where it runs:

- A read calls `check(db, ...)` on the request session.
- A change calls `check(db, ..., change=True)` inside `write_transaction(db)`, before the change
  and in the same transaction. The write lock is then held from the guard to the commit, so the
  Room cannot close in between. (Calling it before `write_transaction` fails there, because the
  guard's first query already opened a transaction.)
- A change that needs a provider call may check once earlier on its own short session, and must
  check again inside `write_transaction`. Only the second check counts.

Error messages are fixed texts. They never contain a Room Code, display name or token.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import Actor, Guest, RegisteredUser, require_signed_in
from app.core.clock import Clock
from app.core.errors import AppError
from app.models import Participant, Room
from app.services.room_codes import match_room_code
from app.services.room_expiry import is_expired


@dataclass(frozen=True)
class StateRejection:
    """A 409 answer for a Room state in which a change is not allowed (step 8)."""

    code: str
    message: str


@dataclass(frozen=True)
class RoomAccess:
    room: Room
    participant: Participant


ROOM_NOT_FOUND_MESSAGE = "Room not found."


def room_not_found() -> AppError:
    """The one answer for a malformed, unknown or expired code (2.5, 5.4)."""
    return AppError(404, "ROOM_NOT_FOUND", ROOM_NOT_FOUND_MESSAGE)


class RoomExpiredError(AppError):
    """The 404 for an expired Room, with the Room's id for the check on access (D-68).

    The client sees exactly the answer of `room_not_found()`. The id only tells the exception
    handler in `app/api/expired_rooms.py` which Room to delete, in its own transaction, after the
    request's transaction has ended. The guard itself still only reads.
    """

    def __init__(self, room_id: int) -> None:
        super().__init__(404, "ROOM_NOT_FOUND", ROOM_NOT_FOUND_MESSAGE)
        self.room_id = room_id


class RoomGuard:
    def __init__(self, clock: Clock) -> None:
        self._clock = clock

    def find_live_room(self, db: Session, raw_code: str) -> Room:
        """Step 4: the Room for a code, or 404 ROOM_NOT_FOUND (malformed, unknown or expired)."""
        code = match_room_code(raw_code)
        if code is None:
            raise room_not_found()
        room = db.scalar(
            select(Room).where(Room.code == code).execution_options(populate_existing=True)
        )
        if room is None:
            raise room_not_found()
        if is_expired(room.last_activity_at, self._clock.now()):
            raise RoomExpiredError(room.id)  # deleted afterwards, in a separate transaction
        return room

    def check(
        self,
        db: Session,
        raw_code: str,
        actor: Actor,
        *,
        change: bool = False,
        host_only: bool = False,
        participant_id: int | None = None,
        rejected_states: Mapping[str, StateRejection] | None = None,
    ) -> RoomAccess:
        """Steps 2 and 4 to 8. The first failing check decides the answer.

        `host_only` is the HOST_ONLY check, `participant_id` is the id the caller may act for
        (FORBIDDEN otherwise) and `rejected_states` maps the Room states in which the request
        is refused to their 409 answer. Steps 7 and 8 apply to reads too; step 6 only to changes.
        """
        if rejected_states is not None and "closed" in rejected_states:
            raise ValueError("`closed` is answered by step 6 (ROOM_CLOSED), not by step 8.")
        signed_in = require_signed_in(actor)  # step 2, 4.5
        room = self.find_live_room(db, raw_code)  # step 4
        participant = self._load_participant(db, room, signed_in)  # step 5, 4.4, 4.6
        if change and room.state == "closed":  # step 6, 5.3
            raise AppError(409, "ROOM_CLOSED", "Voting has ended for this room.")
        if host_only and not participant.is_host:  # step 7
            raise AppError(403, "HOST_ONLY", "Only the Host can do this.")
        if participant_id is not None and participant.id != participant_id:
            raise AppError(403, "FORBIDDEN", "You can only act for yourself.")
        if rejected_states is not None and room.state in rejected_states:  # step 8
            rejection = rejected_states[room.state]
            raise AppError(409, rejection.code, rejection.message)
        return RoomAccess(room=room, participant=participant)

    @staticmethod
    def find_participant(db: Session, room: Room, actor: Actor) -> Participant | None:
        """The Actor's Participant row in this Room, loaded again, or None.
        The Guest pairs in the Actor come from an earlier session, so they only say which ids to
        look for. Joining uses this to find an existing participation (`movie-night-rooms` 2.4,
        2.11); `check` turns None into 403 NOT_A_PARTICIPANT.
        """
        query = select(Participant).where(Participant.room_id == room.id)
        if isinstance(actor, RegisteredUser):
            query = query.where(Participant.user_id == actor.user_id)
        elif isinstance(actor, Guest):
            ids = [pid for room_id, pid in actor.participations if room_id == room.id]
            query = query.where(Participant.id.in_(ids))
        else:
            return None
        return db.scalars(query.execution_options(populate_existing=True)).first()

    @classmethod
    def _load_participant(
        cls, db: Session, room: Room, actor: RegisteredUser | Guest
    ) -> Participant:
        participant = cls.find_participant(db, room, actor)
        if participant is None:
            raise AppError(403, "NOT_A_PARTICIPANT", "You are not a Participant of this Room.")
        return participant
