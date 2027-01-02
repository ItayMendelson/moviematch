"""Voting tables (`group-recommendations-and-voting` design, Data Models; task 1, D-96, D-97).
The three voting columns of `rooms` are on `Room` in `room.py`.
A Room's Group Recommendation, Ranked Movies and Votes are removed by database cascades from the
Room (BR-16). A Participant's Vote is removed by the cascade from `participants`.
`votes (room_id, movie_id)` references `ranked_movies` with no ON DELETE action (D-96). A Ranked
Movie or Group Recommendation that still has Votes cannot be deleted on its own; only the
cascades from a Room or a Participant remove Votes.
The database does not check that a Vote's `room_id` is the Room of its Participant (D-97).
`VotingService.vote` must check it (`group-recommendations-and-voting` task 5.1).
`movie_id` has no foreign key to `movies`, for the reason given in `catalog.py`.
"""

from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, ForeignKeyConstraint, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UTCDateTime

# Models must not import from `ranking`. A test checks that this equals `ranking.group`.
MAX_RANKED_MOVIES = 5


class GroupRecommendation(Base):
    """The Group Recommendation of one Room. The primary key allows at most one per Room."""

    __tablename__ = "group_recommendations"

    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"), primary_key=True, autoincrement=False
    )
    generated_at: Mapped[datetime] = mapped_column(UTCDateTime())


class RankedMovie(Base):
    """One Ranked Movie of a Group Recommendation. `score` is G rounded to 6 decimals (D-96)."""

    __tablename__ = "ranked_movies"
    __table_args__ = (
        UniqueConstraint("room_id", "movie_id", name="uq_ranked_movies_room_id_movie_id"),
        # Only the short name: the naming convention adds the prefix "ck_ranked_movies_".
        CheckConstraint(f"rank BETWEEN 1 AND {MAX_RANKED_MOVIES}", name="rank"),
    )

    room_id: Mapped[int] = mapped_column(
        ForeignKey("group_recommendations.room_id", ondelete="CASCADE"),
        primary_key=True,
        autoincrement=False,
    )
    rank: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    movie_id: Mapped[int] = mapped_column()
    score: Mapped[float] = mapped_column()


class Vote(Base):
    """A Participant's one Vote (BR-14): `participant_id` is the whole primary key."""

    __tablename__ = "votes"
    __table_args__ = (
        # No ON DELETE action on purpose (D-96).
        ForeignKeyConstraint(
            ["room_id", "movie_id"],
            ["ranked_movies.room_id", "ranked_movies.movie_id"],
            name="fk_votes_room_id_ranked_movies",
        ),
        # Explicit name: the convention only uses the first column.
        Index("ix_votes_room_id_movie_id", "room_id", "movie_id"),
    )

    participant_id: Mapped[int] = mapped_column(
        ForeignKey("participants.id", ondelete="CASCADE"), primary_key=True, autoincrement=False
    )
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="CASCADE"))
    movie_id: Mapped[int] = mapped_column()
    cast_at: Mapped[datetime] = mapped_column(UTCDateTime())
