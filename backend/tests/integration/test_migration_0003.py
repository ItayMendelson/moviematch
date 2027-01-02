"""Migration 0003: the Room tables (`movie-night-rooms` task 1.1), on temporary databases.

Every test upgrades to "0003" and never to "head", so that later migrations do not change what
these tests check, as `test_migration_0002.py` does for "0002".

Nothing here cites a criterion of `movie-night-rooms`. The schema gives "at most one Host", not
the whole of "exactly one Host" (that needs the creating service), and expiry is a later task.
"""

import sqlite3
from pathlib import Path

import pytest
from alembic import command
from alembic.script import ScriptDirectory
from sqlalchemy import CheckConstraint, create_engine, inspect

from app.models import Base
from tests.conftest import alembic_config

ROOM_TABLES = {"rooms", "participants", "session_preferences", "inspiration_movies"}
VOTING_COLUMNS = {"selected_movie_id", "tied_movie_ids", "frozen_vote_counts"}
EARLIER_TABLES = {"users", "sessions", "movies", "genres", "provider_cache"}

# The full, planned names. The naming convention adds "ck_<table>_" to the short model names.
CHECK_NAMES = {
    "rooms": {"ck_rooms_state"},
    "participants": {"ck_participants_display_name_length"},
    "inspiration_movies": {"ck_inspiration_movies_position"},
}
INDEX_NAMES = {
    "ix_participants_room_id",
    "uq_participants_room_id_user_id",
    "uq_participants_one_host_per_room",
}


@pytest.fixture
def url(tmp_path: Path) -> str:
    return f"sqlite:///{(tmp_path / 'migration.db').as_posix()}"


def _path(url: str) -> str:
    return url.removeprefix("sqlite:///")


def _tables(url: str) -> set[str]:
    engine = create_engine(url)
    try:
        return set(inspect(engine).get_table_names()) - {"alembic_version"}
    finally:
        engine.dispose()


def test_0003_follows_0002(url: str) -> None:
    script = ScriptDirectory.from_config(alembic_config(url))
    assert script.get_revision("0003").down_revision == "0002"


def test_upgrade_from_0002_adds_only_the_room_tables_and_keeps_existing_data(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0002")
    with sqlite3.connect(_path(url)) as connection:
        connection.execute(
            "INSERT INTO users (id, email, display_name, password_hash, created_at) "
            "VALUES (7, 'ada@example.test', 'Ada', 'synthetic-hash', '2027-01-01 12:00:00')"
        )
        connection.execute(
            "INSERT INTO sessions (id, user_id, token_hash, created_at, expires_at) "
            "VALUES (3, 7, 'synthetic-token-hash', '2027-01-01 12:00:00', '2027-01-08 12:00:00')"
        )
        connection.execute(
            "INSERT INTO movies (id, title, year, poster_path, genre_ids, fetched_at) "
            "VALUES (11, 'Synthetic Film', 2020, NULL, '[1, 2]', '2027-01-01 12:00:00')"
        )
        connection.execute(
            "INSERT INTO genres (id, name, fetched_at) VALUES (35, 'Comedy', '2027-01-01 12:00:00')"
        )
        connection.execute(
            "INSERT INTO provider_cache (key, movie_ids, fetched_at) "
            "VALUES ('popular', '[11]', '2027-01-01 12:00:00')"
        )
    assert _tables(url) == EARLIER_TABLES

    command.upgrade(config, "0003")

    assert _tables(url) == EARLIER_TABLES | ROOM_TABLES
    with sqlite3.connect(_path(url)) as connection:
        assert connection.execute("SELECT id, email FROM users").fetchall() == [
            (7, "ada@example.test")
        ]
        assert connection.execute("SELECT id, user_id FROM sessions").fetchall() == [(3, 7)]
        assert connection.execute("SELECT id, title FROM movies").fetchall() == [
            (11, "Synthetic Film")
        ]
        assert connection.execute("SELECT id, name FROM genres").fetchall() == [(35, "Comedy")]
        assert connection.execute("SELECT key FROM provider_cache").fetchall() == [("popular",)]


def test_downgrade_to_0002_drops_only_the_room_tables_and_keeps_data(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0003")
    with sqlite3.connect(_path(url)) as connection:
        connection.execute(
            "INSERT INTO users (id, email, display_name, password_hash, created_at) "
            "VALUES (1, 'bo@example.test', 'Bo', 'synthetic-hash', '2027-01-01 12:00:00')"
        )
        connection.execute(
            "INSERT INTO rooms (code, state, created_at, last_activity_at) "
            "VALUES ('AAAAAA', 'collecting', '2027-01-01 12:00:00', '2027-01-01 12:00:00')"
        )

    command.downgrade(config, "0002")

    assert _tables(url) == EARLIER_TABLES
    with sqlite3.connect(_path(url)) as connection:
        assert connection.execute("SELECT email FROM users").fetchall() == [("bo@example.test",)]
    command.upgrade(config, "0003")  # the downgrade left nothing behind that blocks an upgrade
    assert _tables(url) == EARLIER_TABLES | ROOM_TABLES


def test_the_migrated_database_has_exactly_the_planned_check_names(url: str) -> None:
    command.upgrade(alembic_config(url), "0003")
    engine = create_engine(url)
    try:
        inspector = inspect(engine)
        migrated = {
            table: {c["name"] for c in inspector.get_check_constraints(table)}
            for table in inspector.get_table_names()
            if table != "alembic_version"
        }
    finally:
        engine.dispose()
    assert {table: names for table, names in migrated.items() if names} == CHECK_NAMES


def test_the_models_give_the_same_check_names_as_the_migration() -> None:
    """compare_metadata ignores CHECK constraints, so this is checked here."""
    from_models = {
        name: {
            c.name for c in Base.metadata.tables[name].constraints if isinstance(c, CheckConstraint)
        }
        for name in ROOM_TABLES  # the voting tables are checked in test_migration_0004.py
    }
    assert {table: names for table, names in from_models.items() if names} == CHECK_NAMES


def test_the_participant_indexes_have_their_explicit_names_and_conditions(url: str) -> None:
    command.upgrade(alembic_config(url), "0003")
    with sqlite3.connect(_path(url)) as connection:
        rows = connection.execute(
            "SELECT name, sql FROM sqlite_master "
            "WHERE type = 'index' AND tbl_name = 'participants' AND sql IS NOT NULL"
        ).fetchall()
    indexes = dict(rows)
    assert set(indexes) == INDEX_NAMES
    assert "UNIQUE" not in indexes["ix_participants_room_id"]
    assert "UNIQUE" in indexes["uq_participants_room_id_user_id"]
    assert "WHERE user_id IS NOT NULL" in indexes["uq_participants_room_id_user_id"]
    assert "UNIQUE" in indexes["uq_participants_one_host_per_room"]
    assert "WHERE is_host = 1" in indexes["uq_participants_one_host_per_room"]


def test_the_foreign_keys_follow_the_design(url: str) -> None:
    """Cascades from Room to everything below it, and none on participants.user_id (D-93)."""
    command.upgrade(alembic_config(url), "0003")
    engine = create_engine(url)
    try:
        inspector = inspect(engine)

        def foreign_keys(table: str) -> dict[tuple[str, ...], tuple[str, str | None]]:
            return {
                tuple(fk["constrained_columns"]): (
                    fk["referred_table"],
                    fk["options"].get("ondelete"),
                )
                for fk in inspector.get_foreign_keys(table)
            }

        assert foreign_keys("participants") == {
            ("room_id",): ("rooms", "CASCADE"),
            ("user_id",): ("users", None),
        }
        assert foreign_keys("session_preferences") == {
            ("participant_id",): ("participants", "CASCADE")
        }
        assert foreign_keys("inspiration_movies") == {
            ("participant_id",): ("session_preferences", "CASCADE")
        }  # no foreign key on movie_id, and none on preferred_genre_id above
        assert foreign_keys("rooms") == {}
    finally:
        engine.dispose()


def test_the_room_tables_follow_the_design_keys(url: str) -> None:
    command.upgrade(alembic_config(url), "0003")
    engine = create_engine(url)
    try:
        inspector = inspect(engine)
        pk = {t: inspector.get_pk_constraint(t)["constrained_columns"] for t in ROOM_TABLES}
        assert pk == {
            "rooms": ["id"],
            "participants": ["id"],
            "session_preferences": ["participant_id"],
            "inspiration_movies": ["participant_id", "position"],
        }
        unique = {
            (t, tuple(u["column_names"]))
            for t in ROOM_TABLES
            for u in inspector.get_unique_constraints(t)
        }
        assert unique == {
            ("rooms", ("code",)),
            ("participants", ("guest_token_hash",)),
            ("inspiration_movies", ("participant_id", "movie_id")),
        }
        rooms = {c["name"]: c for c in inspector.get_columns("rooms")}
        assert all(not c["nullable"] for c in rooms.values())
        participants = {c["name"]: c for c in inspector.get_columns("participants")}
        assert participants["user_id"]["nullable"] is True
        assert participants["guest_token_hash"]["nullable"] is True
        assert participants["display_name"]["nullable"] is False
        preferences = {c["name"]: c for c in inspector.get_columns("session_preferences")}
        assert preferences["preferred_genre_id"]["nullable"] is True
    finally:
        engine.dispose()


def test_upgrade_can_run_twice_without_error(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0003")
    command.upgrade(config, "0003")  # already at 0003: nothing to do
    assert _tables(url) == EARLIER_TABLES | ROOM_TABLES


def test_the_models_and_the_database_agree_on_the_room_columns(url: str) -> None:
    command.upgrade(alembic_config(url), "0003")
    engine = create_engine(url)
    try:
        inspector = inspect(engine)
        for name in ROOM_TABLES:
            model_columns = {c.name for c in Base.metadata.tables[name].columns}
            if name == "rooms":
                model_columns -= VOTING_COLUMNS  # added by 0004
            assert {c["name"] for c in inspector.get_columns(name)} == model_columns
    finally:
        engine.dispose()
