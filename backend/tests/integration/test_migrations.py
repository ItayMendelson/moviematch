"""Alembic migrations 0001 (users and sessions, task 2.1), 0002 (movie catalog, task 3.2),
0003 (Room tables, `movie-night-rooms` task 1.1) and 0004 (voting data model,
`group-recommendations-and-voting` task 1)."""

from alembic import command
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import Engine, inspect

from app.models import Base
from tests.conftest import alembic_config

# Every column that may hold personal data, per table. Later migrations extend this list, and
# 11.6 allows only display name, email, password hash, Ratings, Shown Movies and Room activity.
ALLOWED_COLUMNS = {
    "users": {
        "id",
        "email",
        "display_name",
        "password_hash",
        "notice_acknowledged_at",
        "created_at",
    },
    "sessions": {"id", "user_id", "token_hash", "created_at", "expires_at"},
    # Catalog tables (task 3.2) hold Movie Data Provider data only, with no user or Room data.
    "movies": {"id", "title", "year", "poster_path", "genre_ids", "fetched_at"},
    "genres": {"id", "name", "fetched_at"},
    "provider_cache": {"key", "movie_ids", "fetched_at"},
    # Room tables (`movie-night-rooms` task 1.1). A Guest has a display name and the hash of a
    # token, nothing else (BR-16, `security-privacy.md`). Session Preferences are shown to the Room.
    # The voting columns of `rooms` and the voting tables (`group-recommendations-and-voting`
    # task 1) hold Movie IDs, Vote choices and times only. A Vote belongs to a Participant and is
    # deleted with the Room or the Participant (BR-16).
    "rooms": {
        "id",
        "code",
        "state",
        "version",
        "created_at",
        "last_activity_at",
        "selected_movie_id",
        "tied_movie_ids",
        "frozen_vote_counts",
    },
    "participants": {
        "id",
        "room_id",
        "user_id",
        "display_name",
        "guest_token_hash",
        "is_host",
        "joined_at",
    },
    "session_preferences": {"participant_id", "preferred_genre_id", "submitted_at"},
    "inspiration_movies": {"participant_id", "position", "movie_id"},
    "group_recommendations": {"room_id", "generated_at"},
    "ranked_movies": {"room_id", "rank", "movie_id", "score"},
    "votes": {"participant_id", "room_id", "movie_id", "cast_at"},
}


def test_req_11_6_schema_has_only_the_allowed_tables_and_columns(engine: Engine) -> None:
    """taste-profile-and-recommendations 11.6

    Schema check: no table or column beyond the allowed personal data. A Session stores only
    the hash of its token.
    """
    inspector = inspect(engine)
    tables = set(inspector.get_table_names()) - {"alembic_version"}
    assert tables == set(ALLOWED_COLUMNS)
    for table, allowed in ALLOWED_COLUMNS.items():
        assert {c["name"] for c in inspector.get_columns(table)} == allowed


def test_sessions_cascade_with_their_user(engine: Engine) -> None:
    (foreign_key,) = inspect(engine).get_foreign_keys("sessions")
    assert foreign_key["referred_table"] == "users"
    assert foreign_key["options"].get("ondelete") == "CASCADE"


def test_unique_email_and_token_hash(engine: Engine) -> None:
    inspector = inspect(engine)
    unique = {
        (table, tuple(u["column_names"]))
        for table in ("users", "sessions")
        for u in inspector.get_unique_constraints(table)
    }
    assert ("users", ("email",)) in unique
    assert ("sessions", ("token_hash",)) in unique


def test_models_match_the_migration(engine: Engine) -> None:
    with engine.connect() as connection:
        context = MigrationContext.configure(connection, opts={"compare_type": True})
        assert compare_metadata(context, Base.metadata) == []


def test_downgrade_removes_all_tables(database_url: str, engine: Engine) -> None:
    command.downgrade(alembic_config(database_url), "base")
    assert set(inspect(engine).get_table_names()) == {"alembic_version"}
