"""Voting data model: voting columns of rooms, group_recommendations, ranked_movies, votes.

`group-recommendations-and-voting` task 1 (D-96 to D-98).

The three `rooms` columns are added with plain ADD COLUMN and removed with plain DROP COLUMN. A
batch "recreate" of `rooms` would drop the table while foreign keys are on, and the cascades would
delete every Participant. For the same reason `rooms` gets no CHECK and no foreign key here.

Revision ID: 0004
Revises: 0003
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # No foreign key to `movies` (D-28). none_as_null: None is stored as SQL NULL (D-98).
    op.add_column("rooms", sa.Column("selected_movie_id", sa.Integer(), nullable=True))
    op.add_column("rooms", sa.Column("tied_movie_ids", sa.JSON(none_as_null=True), nullable=True))
    op.add_column(
        "rooms", sa.Column("frozen_vote_counts", sa.JSON(none_as_null=True), nullable=True)
    )

    op.create_table(
        "group_recommendations",
        sa.Column("room_id", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("generated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["room_id"],
            ["rooms.id"],
            name=op.f("fk_group_recommendations_room_id_rooms"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("room_id", name=op.f("pk_group_recommendations")),
    )
    op.create_table(
        "ranked_movies",
        sa.Column("room_id", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("rank", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("movie_id", sa.Integer(), nullable=False),
        # Double, as `Mapped[float]` gives: an 8-byte REAL on SQLite (D-96).
        sa.Column("score", sa.Double(), nullable=False),
        sa.CheckConstraint("rank BETWEEN 1 AND 5", name=op.f("ck_ranked_movies_rank")),
        sa.ForeignKeyConstraint(
            ["room_id"],
            ["group_recommendations.room_id"],
            name=op.f("fk_ranked_movies_room_id_group_recommendations"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("room_id", "rank", name=op.f("pk_ranked_movies")),
        sa.UniqueConstraint("room_id", "movie_id", name=op.f("uq_ranked_movies_room_id_movie_id")),
    )
    op.create_table(
        "votes",
        sa.Column("participant_id", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("room_id", sa.Integer(), nullable=False),
        sa.Column("movie_id", sa.Integer(), nullable=False),
        sa.Column("cast_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["participant_id"],
            ["participants.id"],
            name=op.f("fk_votes_participant_id_participants"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["room_id"], ["rooms.id"], name=op.f("fk_votes_room_id_rooms"), ondelete="CASCADE"
        ),
        # No ON DELETE action on purpose (D-96).
        sa.ForeignKeyConstraint(
            ["room_id", "movie_id"],
            ["ranked_movies.room_id", "ranked_movies.movie_id"],
            name=op.f("fk_votes_room_id_ranked_movies"),
        ),
        sa.PrimaryKeyConstraint("participant_id", name=op.f("pk_votes")),
    )
    op.create_index(
        op.f("ix_votes_room_id_movie_id"), "votes", ["room_id", "movie_id"], unique=False
    )


def downgrade() -> None:
    # Discards all voting data. The Rooms, Participants and Session Preferences stay.
    op.drop_index(op.f("ix_votes_room_id_movie_id"), table_name="votes")
    op.drop_table("votes")
    op.drop_table("ranked_movies")
    op.drop_table("group_recommendations")
    op.drop_column("rooms", "frozen_vote_counts")
    op.drop_column("rooms", "tied_movie_ids")
    op.drop_column("rooms", "selected_movie_id")
