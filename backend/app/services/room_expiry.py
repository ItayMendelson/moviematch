"""When a Room is expired, and deleting expired Rooms (`movie-night-rooms` 5.1, 5.4, BR-16).

The lifetime and the comparison live only here, so that `RoomGuard` (answers 404), the check on
access and the cleanup loop cannot disagree about the boundary. A Room is expired when its last
Activity is [24] hours old or older.

Deleting repeats the expiry condition inside the DELETE statement itself, in its own
`write_transaction`, so a Room that got Activity after it was seen expired is not deleted.
The database cascades remove its Participants (with Guest data), Session Preferences and their
Inspiration Movies, the Group Recommendation with its Ranked Movies, and the Votes (D-96).
"""

from datetime import datetime, timedelta

from sqlalchemy import delete
from sqlalchemy.orm import Session, sessionmaker

from app.core.clock import Clock
from app.core.db import write_transaction
from app.models import Room

ROOM_LIFETIME = timedelta(hours=24)  # [24 hours] of inactivity, BR-16


def is_expired(last_activity_at: datetime, now: datetime) -> bool:
    return now - last_activity_at >= ROOM_LIFETIME


def expiry_cutoff(now: datetime) -> datetime:
    """Rooms with `last_activity_at <= cutoff` are expired. Same boundary as `is_expired`."""
    return now - ROOM_LIFETIME


class RoomExpiry:
    def __init__(self, session_factory: sessionmaker[Session], clock: Clock) -> None:
        self._session_factory = session_factory
        self._clock = clock

    def delete_expired(self) -> int:
        """Delete every expired Room (the cleanup loop, 5.1). Returns how many were deleted."""
        cutoff = expiry_cutoff(self._clock.now())
        with self._session_factory() as db, write_transaction(db):
            result = db.execute(
                delete(Room)
                .where(Room.last_activity_at <= cutoff)
                .execution_options(synchronize_session=False)
            )
            return int(result.rowcount or 0)  # type: ignore[attr-defined]

    def delete_if_expired(self, room_id: int) -> bool:
        """Delete one Room if it is still expired (the check on access, 5.4). True if deleted."""
        cutoff = expiry_cutoff(self._clock.now())
        with self._session_factory() as db, write_transaction(db):
            result = db.execute(
                delete(Room)
                .where(Room.id == room_id, Room.last_activity_at <= cutoff)
                .execution_options(synchronize_session=False)
            )
            return bool(result.rowcount)  # type: ignore[attr-defined]
