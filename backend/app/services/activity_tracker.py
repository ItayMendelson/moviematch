"""ActivityTracker: the one place that records Activity on a Room (`movie-night-rooms` 5.2).

Activity is joining, submitting or changing a Session Preference, voting and Host actions.
Read-only views are not Activity, and `RoomGuard` never calls this class.
"""

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.clock import Clock
from app.models import Room


class ActivityTracker:
    def __init__(self, clock: Clock) -> None:
        self._clock = clock

    def record(self, db: Session, room_id: int) -> Room:
        """Set `last_activity_at` to now and raise `version` by 1. Returns the refreshed Room.

        Must run inside `write_transaction`. The update is one SQL statement, so two changes
        cannot overwrite each other's version, and the Room object of this session is reloaded
        afterwards, because the session does not expire objects on commit.
        """
        if not db.in_transaction():
            raise RuntimeError("record() must run inside write_transaction().")
        updated = db.execute(
            update(Room)
            .where(Room.id == room_id)
            .values(last_activity_at=self._clock.now(), version=Room.version + 1)
            .returning(Room.id)
            .execution_options(synchronize_session=False)
        ).first()
        if updated is None:
            raise LookupError("No Room to record Activity for.")
        return db.execute(
            select(Room).where(Room.id == room_id).execution_options(populate_existing=True)
        ).scalar_one()
