"""Room tables: rooms, participants, session_preferences, inspiration_movies (rooms task 1.1).

The voting columns and tables are added by `group-recommendations-and-voting` task 1.

Revision ID: 0003
Revises: 0002
Create Date: 2027-01-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "rooms",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("code", sa.String(length=6), nullable=False),
        sa.Column("state", sa.String(length=20), nullable=False),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("last_activity_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "state IN ('collecting', 'voting', 'awaiting_host_choice', 'closed')",
            name=op.f("ck_rooms_state"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_rooms")),
        sa.UniqueConstraint("code", name=op.f("uq_rooms_code")),
    )
    op.create_table(
        "participants",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("room_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("display_name", sa.String(length=40), nullable=False),
        sa.Column("guest_token_hash", sa.String(length=64), nullable=True),
        sa.Column("is_host", sa.Boolean(), nullable=False),
        sa.Column("joined_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint(
            "length(display_name) BETWEEN 1 AND 40",
            name=op.f("ck_participants_display_name_length"),
        ),
        sa.ForeignKeyConstraint(
            ["room_id"],
            ["rooms.id"],
            name=op.f("fk_participants_room_id_rooms"),
            ondelete="CASCADE",
        ),
        # No ON DELETE action on purpose (D-93).
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_participants_user_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_participants")),
        sa.UniqueConstraint("guest_token_hash", name=op.f("uq_participants_guest_token_hash")),
    )
    op.create_index(op.f("ix_participants_room_id"), "participants", ["room_id"], unique=False)
    op.create_index(
        op.f("uq_participants_room_id_user_id"),
        "participants",
        ["room_id", "user_id"],
        unique=True,
        sqlite_where=sa.text("user_id IS NOT NULL"),
    )
    op.create_index(
        op.f("uq_participants_one_host_per_room"),
        "participants",
        ["room_id"],
        unique=True,
        sqlite_where=sa.text("is_host = 1"),
    )
    op.create_table(
        "session_preferences",
        sa.Column("participant_id", sa.Integer(), nullable=False),
        sa.Column("preferred_genre_id", sa.Integer(), nullable=True),
        sa.Column("submitted_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["participant_id"],
            ["participants.id"],
            name=op.f("fk_session_preferences_participant_id_participants"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("participant_id", name=op.f("pk_session_preferences")),
    )
    op.create_table(
        "inspiration_movies",
        sa.Column("participant_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("movie_id", sa.Integer(), nullable=False),
        sa.CheckConstraint("position IN (1, 2)", name=op.f("ck_inspiration_movies_position")),
        sa.ForeignKeyConstraint(
            ["participant_id"],
            ["session_preferences.participant_id"],
            name=op.f("fk_inspiration_movies_participant_id_session_preferences"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("participant_id", "position", name=op.f("pk_inspiration_movies")),
        sa.UniqueConstraint(
            "participant_id",
            "movie_id",
            name=op.f("uq_inspiration_movies_participant_id_movie_id"),
        ),
    )


def downgrade() -> None:
    op.drop_table("inspiration_movies")
    op.drop_table("session_preferences")
    op.drop_index(op.f("uq_participants_one_host_per_room"), table_name="participants")
    op.drop_index(op.f("uq_participants_room_id_user_id"), table_name="participants")
    op.drop_index(op.f("ix_participants_room_id"), table_name="participants")
    op.drop_table("participants")
    op.drop_table("rooms")
