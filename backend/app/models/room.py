"""Room tables (`movie-night-rooms` design, Data Models).

The three voting columns of `rooms` (`selected_movie_id`, `tied_movie_ids`,
`frozen_vote_counts`) are at the end of `Room`. The voting tables are in `voting.py`. Both belong
to `group-recommendations-and-voting` (task 1, migration 0004, D-98).
A Room's rows are removed by database cascades, so deleting a Room deletes its
Participants, Session Preferences and Inspiration Movies (BR-16).

`participants.user_id` has no ON DELETE action on purpose (D-93): deleting a user who is still a
Participant fails, so that `RoomMembershipService.handle_account_deleted` must run first and a
cascade can never leave a Room without its Host (BR-20).

`movie_id` and `preferred_genre_id` have no foreign key, for the reason given in `catalog.py`.
"""

from datetime import datetime

from sqlalchemy import JSON, CheckConstraint, ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UTCDateTime

ROOM_STATES = ("collecting", "voting", "awaiting_host_choice", "closed")
MAX_INSPIRATION_MOVIES = 2
MAX_DISPLAY_NAME_LENGTH = 40


class Room(Base):
    """A Movie Night Room. `code` is stored uppercase (Matching, `movie-night-rooms` 3.1)."""

    __tablename__ = "rooms"
    __table_args__ = (
        # Only the short name: the naming convention adds the prefix "ck_rooms_".
        CheckConstraint(
            "state IN (" + ", ".join(f"'{s}'" for s in ROOM_STATES) + ")", name="state"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(6), unique=True)
    state: Mapped[str] = mapped_column(String(20))
    version: Mapped[int] = mapped_column(server_default=text("1"))  # D-94
    created_at: Mapped[datetime] = mapped_column(UTCDateTime())
    last_activity_at: Mapped[datetime] = mapped_column(UTCDateTime())
    # Voting columns (`group-recommendations-and-voting` design, Data Models; D-98). All are NULL
    # until voting reaches the matching step. No foreign key to `movies` (D-28, `catalog.py`).
    selected_movie_id: Mapped[int | None] = mapped_column()
    # Movie IDs in rank order. `none_as_null` stores None as SQL NULL, not as the JSON text "null".
    tied_movie_ids: Mapped[list[int] | None] = mapped_column(JSON(none_as_null=True))
    # JSON object keys are always strings: Movie IDs are read back as "603", not 603. The
    # VotingService converts them with int() (D-98).
    frozen_vote_counts: Mapped[dict[str, int] | None] = mapped_column(JSON(none_as_null=True))


class Participant(Base):
    """A Registered User or Guest in one Room. Only the SHA-256 hash of a Guest token is stored."""

    __tablename__ = "participants"
    __table_args__ = (
        # Explicit names: the convention would call both partial indexes and the plain index
        # below "ix_participants_room_id".
        Index(
            "uq_participants_room_id_user_id",
            "room_id",
            "user_id",
            unique=True,
            sqlite_where=text("user_id IS NOT NULL"),
        ),
        # At most one Host per Room (BR-20). "At least one" is the creating service's job.
        Index(
            "uq_participants_one_host_per_room",
            "room_id",
            unique=True,
            sqlite_where=text("is_host = 1"),
        ),
        CheckConstraint(
            f"length(display_name) BETWEEN 1 AND {MAX_DISPLAY_NAME_LENGTH}",
            name="display_name_length",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))  # no ON DELETE (D-93)
    display_name: Mapped[str] = mapped_column(String(MAX_DISPLAY_NAME_LENGTH))
    guest_token_hash: Mapped[str | None] = mapped_column(String(64), unique=True)
    is_host: Mapped[bool] = mapped_column()
    joined_at: Mapped[datetime] = mapped_column(UTCDateTime())


class SessionPreference(Base):
    """A Participant's Session Preference. Without Inspiration Movies it holds a Preferred Genre.

    That one of the two is given, never both, is checked by `SessionPreferenceService` (BR-6).
    """

    __tablename__ = "session_preferences"

    participant_id: Mapped[int] = mapped_column(
        ForeignKey("participants.id", ondelete="CASCADE"), primary_key=True
    )
    preferred_genre_id: Mapped[int | None] = mapped_column()
    submitted_at: Mapped[datetime] = mapped_column(UTCDateTime())


class InspirationMovie(Base):
    """One of the one or two Inspiration Movies of a Session Preference."""

    __tablename__ = "inspiration_movies"
    __table_args__ = (
        UniqueConstraint(
            "participant_id", "movie_id", name="uq_inspiration_movies_participant_id_movie_id"
        ),  # the same Movie twice is invalid (`movie-night-rooms` 3.7)
        CheckConstraint(f"position IN (1, {MAX_INSPIRATION_MOVIES})", name="position"),
    )

    participant_id: Mapped[int] = mapped_column(
        ForeignKey("session_preferences.participant_id", ondelete="CASCADE"), primary_key=True
    )
    position: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    movie_id: Mapped[int] = mapped_column()
