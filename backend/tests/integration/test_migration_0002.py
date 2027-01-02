"""Migration 0002: the movie catalog tables (taste task 3.2), on temporary databases.

Every test upgrades to "0002" and not to "head", so that later migrations do not change what
these tests check.
"""

import sqlite3
from pathlib import Path

import pytest
from alembic import command
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, inspect

from tests.conftest import alembic_config

DESIGN_COLUMNS = {
    "movies": {"id", "title", "year", "poster_path", "genre_ids", "fetched_at"},
    "genres": {"id", "name", "fetched_at"},
    "provider_cache": {"key", "movie_ids", "fetched_at"},
}
CATALOG_TABLES = set(DESIGN_COLUMNS)


@pytest.fixture
def url(tmp_path: Path) -> str:
    return f"sqlite:///{(tmp_path / 'migration.db').as_posix()}"


def _tables(url: str) -> set[str]:
    engine = create_engine(url)
    try:
        return set(inspect(engine).get_table_names()) - {"alembic_version"}
    finally:
        engine.dispose()


def test_there_is_exactly_one_migration_head(url: str) -> None:
    script = ScriptDirectory.from_config(alembic_config(url))
    assert len(script.get_heads()) == 1  # the head itself is checked in test_migration_0003.py
    assert script.get_revision("0002").down_revision == "0001"  # follows the earlier head


def test_upgrade_from_an_empty_database_creates_the_catalog_tables(url: str) -> None:
    command.upgrade(alembic_config(url), "0002")
    assert _tables(url) == {"users", "sessions"} | CATALOG_TABLES  # no unrelated tables


def test_the_catalog_tables_follow_the_design(url: str) -> None:
    """taste-profile-and-recommendations design, Data Models: columns, types, keys"""
    command.upgrade(alembic_config(url), "0002")
    engine = create_engine(url)
    try:
        inspector = inspect(engine)
        for table, names in DESIGN_COLUMNS.items():
            columns = {c["name"]: c for c in inspector.get_columns(table)}
            assert set(columns) == names
            assert columns["fetched_at"]["nullable"] is False
        movies = {c["name"]: c for c in inspector.get_columns("movies")}
        assert movies["year"]["nullable"] is True  # year null
        assert movies["poster_path"]["nullable"] is True  # poster_path null
        assert movies["title"]["nullable"] is False
        assert movies["genre_ids"]["nullable"] is False
        assert inspector.get_pk_constraint("movies")["constrained_columns"] == ["id"]
        assert inspector.get_pk_constraint("genres")["constrained_columns"] == ["id"]
        assert inspector.get_pk_constraint("provider_cache")["constrained_columns"] == ["key"]
        assert str(movies["id"]["type"]) == "INTEGER"
        assert "JSON" in str(movies["genre_ids"]["type"]).upper()
    finally:
        engine.dispose()


def test_upgrade_keeps_existing_users_and_sessions(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0001")
    with sqlite3.connect(url.removeprefix("sqlite:///")) as connection:
        connection.execute(
            "INSERT INTO users (id, email, display_name, password_hash, created_at) "
            "VALUES (7, 'ada@example.test', 'Ada', 'synthetic-hash', '2027-01-01 12:00:00')"
        )
        connection.execute(
            "INSERT INTO sessions (id, user_id, token_hash, created_at, expires_at) "
            "VALUES (3, 7, 'synthetic-token-hash', '2027-01-01 12:00:00', '2027-01-08 12:00:00')"
        )
    assert _tables(url) == {"users", "sessions"}

    command.upgrade(config, "0002")

    with sqlite3.connect(url.removeprefix("sqlite:///")) as connection:
        users = connection.execute("SELECT id, email, display_name, password_hash FROM users")
        assert users.fetchall() == [(7, "ada@example.test", "Ada", "synthetic-hash")]
        sessions = connection.execute("SELECT id, user_id, token_hash FROM sessions")
        assert sessions.fetchall() == [(3, 7, "synthetic-token-hash")]
    assert _tables(url) == {"users", "sessions"} | CATALOG_TABLES


def test_downgrade_drops_only_the_catalog_tables_and_keeps_user_data(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0002")
    with sqlite3.connect(url.removeprefix("sqlite:///")) as connection:
        connection.execute(
            "INSERT INTO users (id, email, display_name, password_hash, created_at) "
            "VALUES (1, 'bo@example.test', 'Bo', 'synthetic-hash', '2027-01-01 12:00:00')"
        )
    command.downgrade(config, "0001")
    assert _tables(url) == {"users", "sessions"}
    with sqlite3.connect(url.removeprefix("sqlite:///")) as connection:
        assert connection.execute("SELECT email FROM users").fetchall() == [("bo@example.test",)]


def test_upgrade_can_run_twice_without_error(url: str) -> None:
    config = alembic_config(url)
    command.upgrade(config, "0002")
    command.upgrade(config, "0002")  # already at 0002: nothing to do
    assert _tables(url) == {"users", "sessions"} | CATALOG_TABLES
