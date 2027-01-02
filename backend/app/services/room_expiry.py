"""When a Room is expired (`movie-night-rooms` 5.1, 5.4, BR-16).

The lifetime and the comparison live only here, so that `RoomGuard` (answers 404) and the
cleanup loop (deletes the Room, `movie-night-rooms` task 6) cannot disagree about the boundary.
A Room is expired when its last Activity is [24] hours old or older.
"""

from datetime import datetime, timedelta

ROOM_LIFETIME = timedelta(hours=24)  # [24 hours] of inactivity, BR-16


def is_expired(last_activity_at: datetime, now: datetime) -> bool:
    return now - last_activity_at >= ROOM_LIFETIME


def expiry_cutoff(now: datetime) -> datetime:
    """Rooms with `last_activity_at <= cutoff` are expired. Same boundary as `is_expired`."""
    return now - ROOM_LIFETIME
