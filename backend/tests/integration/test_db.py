"""core/db: SQLite pragmas, BEGIN IMMEDIATE and UTC datetimes (structure.md, core/db)."""

import sqlite3
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest
from sqlalchemy import Engine, func, select, text
from sqlalchemy.exc import IntegrityError, StatementError

from app.core.db import TransactionAlreadyOpenError, make_session_factory, write_transaction
from app.models import User, UserSession

NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
FAKE_HASH = "not-a-real-argon2-hash"


def _user(email: str = "ada@example.test") -> User:
    return User(email=email, display_name="Ada", password_hash=FAKE_HASH, created_at=NOW)


def _session_row(user_id: int, token_hash: str = "a" * 64) -> UserSession:
    return UserSession(
        user_id=user_id, token_hash=token_hash, created_at=NOW, expires_at=NOW + timedelta(days=7)
    )


def test_every_new_connection_has_foreign_keys_and_wal(engine: Engine) -> None:
    with engine.connect() as first, engine.connect() as second:
        for connection in (first, second):
            assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
            assert connection.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal"


def test_foreign_key_violation_is_rejected(engine: Engine) -> None:
    factory = make_session_factory(engine)
    with factory() as db, pytest.raises(IntegrityError), write_transaction(db):
        db.add(_session_row(user_id=999))


def test_deleting_a_user_deletes_their_sessions(engine: Engine) -> None:
    factory = make_session_factory(engine)
    with factory() as db:
        with write_transaction(db):
            user = _user()
            db.add(user)
            db.flush()
            db.add(_session_row(user.id))
        with write_transaction(db):
            db.delete(user)
        assert db.scalar(select(func.count()).select_from(UserSession)) == 0


def test_write_transaction_holds_the_write_lock_from_begin(
    engine: Engine, database_path: Path
) -> None:
    factory = make_session_factory(engine)
    with factory() as db, write_transaction(db):
        # Nothing written yet: only BEGIN IMMEDIATE can already hold the lock.
        other = sqlite3.connect(database_path, timeout=0, isolation_level=None)
        try:
            with pytest.raises(sqlite3.OperationalError, match="locked"):
                other.execute("BEGIN IMMEDIATE")
        finally:
            other.close()


def test_write_transaction_refuses_an_already_open_transaction(engine: Engine) -> None:
    factory = make_session_factory(engine)
    with factory() as db:
        db.execute(select(1))
        with pytest.raises(TransactionAlreadyOpenError), write_transaction(db):
            pass


def test_write_transaction_rolls_back_on_error(engine: Engine) -> None:
    factory = make_session_factory(engine)
    with factory() as db:
        with pytest.raises(RuntimeError), write_transaction(db):
            db.add(_user())
            db.flush()
            raise RuntimeError("abort")
        assert db.scalar(select(func.count()).select_from(User)) == 0


def test_datetimes_are_stored_as_utc_and_read_back_aware(engine: Engine) -> None:
    factory = make_session_factory(engine)
    local = datetime(2027, 1, 1, 14, 30, tzinfo=timezone(timedelta(hours=2)))
    with factory() as db:
        with write_transaction(db):
            user = _user()
            user.created_at = local
            db.add(user)
        stored = db.execute(text("SELECT created_at FROM users")).scalar_one()
        db.expunge_all()
        loaded = db.scalars(select(User)).one()
    assert str(stored).startswith("2027-01-01 12:30:00")
    assert loaded.created_at == local
    assert loaded.created_at.tzinfo is UTC


def test_naive_datetimes_are_rejected(engine: Engine) -> None:
    factory = make_session_factory(engine)
    with factory() as db, pytest.raises(StatementError, match="naive"), write_transaction(db):
        user = _user()
        user.created_at = datetime(2027, 1, 1, 12, 0)  # naive on purpose
        db.add(user)
        db.flush()
