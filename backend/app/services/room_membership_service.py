"""What happens in Rooms when a Registered User's account is deleted (`movie-night-rooms` 5.5).

Called by `AccountService` inside its own `write_transaction`. This class never opens, commits or
rolls back a transaction. Afterwards no `participants` row refers to the user, so deleting the
user row succeeds (D-93). Names are never logged.

- Host of a Room that is not `closed`: the Room is deleted, the database cascades remove the rest
  (`taste-profile-and-recommendations` 3.5, BR-20).
- Host of a `closed` Room: the Room stays, the Host becomes "Deleted user" and keeps `is_host`
  (`taste-profile-and-recommendations` 3.7).
- Not the Host, in any state: the Participant is deleted, and the cascades remove the Session
  Preference and the Vote. Room state, `tied_movie_ids`, `selected_movie_id` and
  `frozen_vote_counts` are not touched (`taste-profile-and-recommendations` 3.4,
  `group-recommendations-and-voting` 4.12).

Every Room that stays gets `version` + 1 so that polling shows the change. `last_activity_at` is
not changed, because account deletion is not Activity (`movie-night-rooms` 5.2).
"""

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.models import Participant, Room

DELETED_USER_NAME = "Deleted user"


class RoomMembershipService:
    def handle_account_deleted(self, db: Session, user_id: int) -> None:
        if not db.in_transaction():
            raise RuntimeError("handle_account_deleted() must run inside write_transaction().")

        rows = db.execute(
            select(Participant.id, Participant.room_id, Participant.is_host, Room.state)
            .join(Room, Room.id == Participant.room_id)
            .where(Participant.user_id == user_id)
        ).all()

        deleted_rooms: list[int] = []
        anonymized: list[int] = []
        removed: list[int] = []
        kept_rooms: set[int] = set()
        for participant_id, room_id, is_host, state in rows:
            if is_host and state != "closed":
                deleted_rooms.append(room_id)  # 3.5
            elif is_host:
                anonymized.append(participant_id)  # 3.7
                kept_rooms.add(room_id)
            else:
                removed.append(participant_id)  # 3.4
                kept_rooms.add(room_id)

        if deleted_rooms:
            db.execute(delete(Room).where(Room.id.in_(deleted_rooms)))
        if anonymized:
            db.execute(
                update(Participant)
                .where(Participant.id.in_(anonymized))
                .values(user_id=None, display_name=DELETED_USER_NAME)
            )
        if removed:
            db.execute(delete(Participant).where(Participant.id.in_(removed)))
        if kept_rooms:
            db.execute(update(Room).where(Room.id.in_(kept_rooms)).values(version=Room.version + 1))
        db.expire_all()  # bulk statements bypass the identity map
