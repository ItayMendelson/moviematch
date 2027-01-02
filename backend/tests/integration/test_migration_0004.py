"""Migration 0004: the voting data model (`group-recommendations-and-voting` task 1).

Every test upgrades to "0004" (or "0003") and never to "head", so that later migrations do not
change what these tests check. That 0004 is the only head is not checked here; a later migration
would make it false, and `test_migration_0002.py` already checks that there is exactly one head.

Nothing here cites a criterion of `group-recommendations-and-voting`. Only the schema exists, and
none of the behavior of 4.1 or 5.1 to 5.3.
"""

import sqlite3
from pathlib import Path
from typing import Any

import pytest
from alembic import command
from alembic.script import ScriptDirectory
from sqlalchemy import CheckConstraint, Float, Integer, create_engine, inspect
from sqlalchemy.types import JSON, DateTime

from app.models import Base
from tests.conftest import alembic_config

VOTING_TABLES = {"group_recommendations", "ranked_movies", "votes"}
VOTING_COLUMNS = {"selected_movie_id", "tied_movie_ids", "frozen_vote_counts"}
ROOM_TABLES = {"rooms", "participants", "session_preferences", "inspiration_movies"}
EARLIER_TABLES = {"users", "sessions", "movies", "genres", "provider_cache"}
# The naming convention adds "ck_<table>_" to the short model names.
VOTING_CHECK_NAMES = {"rooms": {"ck_rooms_state"}, "ranked_movies": {"ck_ranked_movies_rank"}}

# Rows of the tables that exist at 0003, in a fixed order, to compare before and after.
ROOM_DATA_QUERIES = {
    "rooms": "SELECT id, code, state, version, created_at, last_activity_at FROM rooms ORDER BY id",
    "participants": "SELECT * FROM participants ORDER BY id",
    "session_preferences": "SELECT * FROM session_preferences ORDER BY participant_id",
    "inspiration_movies": "SELECT * FROM inspiration_movies ORDER BY participant_id, position",
    "users": "SELECT * FROM users ORDER BY id",
}

TIME = "2027-01-01 12:00:00"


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


def _room_columns(url: str) -> set[str]:
    engine = create_engine(url)
    try:
        return {c["name"] for c in inspect(engine).get_columns("rooms")}
    finally:
        engine.dispose()


def _check_names(url: str) -> dict[str, set[str]]:
    engine = create_engine(url)
    try:
        inspector = inspect(engine)
        return {
            table: names
            for table in inspector.get_table_names()
            if table != "alembic_version"
            if (names := {c["name"] for c in inspector.get_check_constraints(table)})
        }
    finally:
        engine.dispose()


def _seed_rooms(connection: sqlite3.Connection) -> None:
    """One Room with a Host (a user) and a Guest, each with a Session Preference."""
    connection.execute(
        "INSERT INTO users (id, email, display_name, password_hash, created_at) "
        "VALUES (7, 'ada@example.test', 'Ada', 'synthetic-hash', ?)",
        (TIME,),
    )
    connection.execute(
        "INSERT INTO rooms (id, code, state, created_at, last_activity_at) "
        "VALUES (1, 'AAAAAA', 'collecting', ?, ?)",
        (TIME, TIME),
    )
    connection.execute(
        "INSERT INTO participants "
        "(id, room_id, user_id, display_name, guest_token_hash, is_host, joined_at) VALUES "
        "(1, 1, 7, 'Ada', NULL, 1, ?), (2, 1, NULL, 'Gus', 'synthetic-guest-hash', 0, ?)",
        (TIME, TIME),
    )
    connection.execute(
        "INSERT INTO session_preferences (participant_id, preferred_genre_id, submitted_at) "
        "VALUES (1, NULL, ?), (2, 35, ?)",
        (TIME, TIME),
    )
    connection.execute(
        "INSERT INTO inspiration_movies (participant_id, position, movie_id) "
        "VALUES (1, 1, 11), (1, 2, 12)"
    )


def _snapshot(url: str) -> dict[str, list[tuple[Any, ...]]]:
    with sqlite3.connect(_path(url)) as connection:
        return {
            name: connection.execute(query).fetchall() for name, query in ROOM_DATA_QUERIES.items()
        }


def test_0004_follows_0003(url: str) -> None:
    script = ScriptDirectory.from_config(alembic_config(url))
    assert script.get_revision("0004").down_revision == "0003"


def test_upgrade_from_0003_keeps_rooms_participants_preferences_and_inspirations(url: str) -> None:
    """Foreign keys are on during migrations. Recreating `rooms` would cascade-delete them all."""
    config = alembic_config(url)
    command.upgrade(config, "0003")
    with sqlite3.connect(_path(url)) as connection:
        _seed_rooms(connection)
    before = _snapshot(url)
    assert len(before["participants"]) == 2
    assert len(before["inspiration_movies"]) == 2

    command.upgrade(config, "0004")

    assert _snapshot(url) == before
    assert _tables(url) == EARLIER_TABLES | ROOM_TABLES | VOTING_TABLES
    with sqlite3.connect(_path(url)) as connection:
        assert connection.execute(
            "SELECT selected_movie_id, typeof(tied_movie_ids), typeof(frozen_vote_counts) "
            "FROM rooms"
        ).fetchall() == [(None, "null", "null")]  # SQL NULL, not the JSON text 'null'


def test_downgrade_to_0003_keeps_the_same_data_and_a_new_upgrade_works(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0004")
    with sqlite3.connect(_path(url)) as connection:
        _seed_rooms(connection)
        connection.execute(
            "UPDATE rooms SET selected_movie_id = 11, tied_movie_ids = '[11, 12]', "
            'frozen_vote_counts = \'{"11": 1, "12": 1}\' WHERE id = 1'
        )
        connection.execute("INSERT INTO group_recommendations VALUES (1, ?)", (TIME,))
        connection.execute(
            "INSERT INTO ranked_movies (room_id, rank, movie_id, score) "
            "VALUES (1, 1, 11, 0.5), (1, 2, 12, 0.25)"
        )
        connection.execute("INSERT INTO votes VALUES (1, 1, 11, ?)", (TIME,))
    before = _snapshot(url)

    command.downgrade(config, "0003")

    assert _snapshot(url) == before  # Rooms, Participants, Session Preferences, Inspiration Movies
    assert _tables(url) == EARLIER_TABLES | ROOM_TABLES
    assert VOTING_COLUMNS.isdisjoint(_room_columns(url))

    command.upgrade(config, "0004")  # the downgrade left nothing behind that blocks an upgrade
    assert _tables(url) == EARLIER_TABLES | ROOM_TABLES | VOTING_TABLES
    assert _room_columns(url) >= VOTING_COLUMNS
    assert _snapshot(url) == before
    with sqlite3.connect(_path(url)) as connection:
        # The voting data was discarded by the downgrade.
        assert connection.execute("SELECT selected_movie_id FROM rooms").fetchall() == [(None,)]
        assert connection.execute("SELECT count(*) FROM votes").fetchall() == [(0,)]


def test_the_voting_columns_of_rooms_are_nullable_integer_and_json(url: str) -> None:
    command.upgrade(alembic_config(url), "0004")
    engine = create_engine(url)
    try:
        columns = {c["name"]: c for c in inspect(engine).get_columns("rooms")}
    finally:
        engine.dispose()
    assert (
        set(columns)
        == {
            "id",
            "code",
            "state",
            "version",
            "created_at",
            "last_activity_at",
        }
        | VOTING_COLUMNS
    )
    assert isinstance(columns["selected_movie_id"]["type"], Integer)
    assert isinstance(columns["tied_movie_ids"]["type"], JSON)
    assert isinstance(columns["frozen_vote_counts"]["type"], JSON)
    for name in VOTING_COLUMNS:
        assert columns[name]["nullable"] is True
        assert columns[name]["default"] is None
    assert columns["version"]["nullable"] is False  # the older columns are unchanged


def test_the_voting_tables_follow_the_design(url: str) -> None:
    command.upgrade(alembic_config(url), "0004")
    engine = create_engine(url)
    try:
        inspector = inspect(engine)

        def columns(table: str) -> dict[str, tuple[type, bool]]:
            # The reflected types are SQLite subclasses (INTEGER, DATETIME, ...); compare the kind.
            return {
                c["name"]: (
                    next(k for k in (Integer, DateTime, Float) if isinstance(c["type"], k)),
                    bool(c["nullable"]),
                )
                for c in inspector.get_columns(table)
            }

        assert columns("group_recommendations") == {
            "room_id": (Integer, False),
            "generated_at": (DateTime, False),
        }
        ranked = columns("ranked_movies")
        assert set(ranked) == {"room_id", "rank", "movie_id", "score"}
        assert all(not nullable for _, nullable in ranked.values())
        assert ranked["score"][0] is Float
        assert columns("votes") == {
            "participant_id": (Integer, False),
            "room_id": (Integer, False),
            "movie_id": (Integer, False),
            "cast_at": (DateTime, False),
        }

        assert {
            t: inspector.get_pk_constraint(t)["constrained_columns"] for t in VOTING_TABLES
        } == {
            "group_recommendations": ["room_id"],
            "ranked_movies": ["room_id", "rank"],
            "votes": ["participant_id"],
        }
        assert {
            (t, u["name"], tuple(u["column_names"]))
            for t in VOTING_TABLES
            for u in inspector.get_unique_constraints(t)
        } == {("ranked_movies", "uq_ranked_movies_room_id_movie_id", ("room_id", "movie_id"))}

        def foreign_keys(table: str) -> dict[str, tuple[tuple[str, ...], str, str | None]]:
            return {
                fk["name"]: (
                    tuple(fk["constrained_columns"]),
                    fk["referred_table"] + "." + ",".join(fk["referred_columns"]),
                    fk["options"].get("ondelete"),
                )
                for fk in inspector.get_foreign_keys(table)
            }

        assert foreign_keys("group_recommendations") == {
            "fk_group_recommendations_room_id_rooms": (("room_id",), "rooms.id", "CASCADE")
        }
        assert foreign_keys("ranked_movies") == {
            "fk_ranked_movies_room_id_group_recommendations": (
                ("room_id",),
                "group_recommendations.room_id",
                "CASCADE",
            )
        }
        assert foreign_keys("votes") == {
            "fk_votes_participant_id_participants": (
                ("participant_id",),
                "participants.id",
                "CASCADE",
            ),
            "fk_votes_room_id_rooms": (("room_id",), "rooms.id", "CASCADE"),
            # No ON DELETE action on purpose (D-96), and no foreign key on movie_id alone.
            "fk_votes_room_id_ranked_movies": (
                ("room_id", "movie_id"),
                "ranked_movies.room_id,movie_id",
                None,
            ),
        }
        assert foreign_keys("rooms") == {}  # no foreign key on the voting columns (D-28, D-98)

        assert [
            (i["name"], tuple(i["column_names"]), bool(i["unique"]))
            for i in inspector.get_indexes("votes")
        ] == [("ix_votes_room_id_movie_id", ("room_id", "movie_id"), False)]
        assert inspector.get_indexes("ranked_movies") == []
        assert inspector.get_indexes("group_recommendations") == []
    finally:
        engine.dispose()


def test_the_only_check_added_by_0004_is_ck_ranked_movies_rank(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0003")
    at_0003 = _check_names(url)
    command.upgrade(config, "0004")
    at_0004 = _check_names(url)
    assert at_0004 == {**at_0003, "ranked_movies": {"ck_ranked_movies_rank"}}


def test_the_models_give_the_same_check_names_as_the_migration(url: str) -> None:
    """compare_metadata ignores CHECK constraints, so this is checked here."""
    command.upgrade(alembic_config(url), "0004")
    tables = VOTING_TABLES | {"rooms"}
    from_models = {
        name: {
            c.name for c in Base.metadata.tables[name].constraints if isinstance(c, CheckConstraint)
        }
        for name in tables
    }
    assert {t: names for t, names in from_models.items() if names} == VOTING_CHECK_NAMES
    migrated = _check_names(url)
    assert {t: names for t, names in migrated.items() if t in tables} == VOTING_CHECK_NAMES


def test_the_models_and_the_database_agree_on_the_voting_columns(url: str) -> None:
    command.upgrade(alembic_config(url), "0004")
    engine = create_engine(url)
    try:
        inspector = inspect(engine)
        for name in VOTING_TABLES | {"rooms"}:
            model_columns = {c.name for c in Base.metadata.tables[name].columns}
            assert {c["name"] for c in inspector.get_columns(name)} == model_columns
    finally:
        engine.dispose()


def test_upgrade_can_run_twice_without_error(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0004")
    command.upgrade(config, "0004")  # already at 0004: nothing to do
    assert _tables(url) == EARLIER_TABLES | ROOM_TABLES | VOTING_TABLES
