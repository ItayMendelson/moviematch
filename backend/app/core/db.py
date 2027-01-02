"""SQLAlchemy engine and sessions for SQLite (`structure.md`, core/db).

Python's sqlite3 driver starts transactions late, at the first write, and always as DEFERRED.
Following SQLAlchemy's documented recipe, the driver's own transaction handling is switched off
and the engine's "begin" event issues BEGIN itself: BEGIN IMMEDIATE inside `write_transaction`,
so that the write lock is taken at the start and concurrent writers are serialized, and a plain
BEGIN for everything else.
"""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from fastapi import Request
from sqlalchemy import Connection, Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

BUSY_TIMEOUT_MS = 5000
_BEGIN_IMMEDIATE = "mm_begin_immediate"
_ENGINE_LOGGER = "sqlalchemy.engine.Engine"


class _DropResultRows(logging.Filter):
    """SQLAlchemy logs every result row at DEBUG, with emails and password hashes in it, and
    hide_parameters does not cover rows. This drops those records and keeps the SQL (D-65)."""

    def filter(self, record: logging.LogRecord) -> bool:
        return not (isinstance(record.msg, str) and record.msg.startswith("Row "))


def _install_row_filter() -> None:
    logger = logging.getLogger(_ENGINE_LOGGER)
    if not any(isinstance(f, _DropResultRows) for f in logger.filters):
        logger.addFilter(_DropResultRows())


_install_row_filter()


class TransactionAlreadyOpenError(RuntimeError):
    """write_transaction was called on a session that already has an open transaction."""


def make_engine(url: str) -> Engine:
    # SQL parameters hold emails and password hashes. hide_parameters keeps them out of the SQL
    # log and out of exception texts (`security-privacy.md`, Logs; D-65).
    if not url.startswith("sqlite"):
        return create_engine(url, hide_parameters=True)
    engine = create_engine(url, connect_args={"check_same_thread": False}, hide_parameters=True)
    event.listen(engine, "connect", _configure_sqlite_connection)
    event.listen(engine, "begin", _begin)
    return engine


def _configure_sqlite_connection(dbapi_connection: Any, _record: Any) -> None:
    dbapi_connection.isolation_level = None  # the "begin" event issues BEGIN instead
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")  # per connection, so on every connection
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute(f"PRAGMA busy_timeout={BUSY_TIMEOUT_MS}")
    finally:
        cursor.close()


def _begin(conn: Connection) -> None:
    immediate = conn.get_execution_options().get(_BEGIN_IMMEDIATE, False)
    conn.exec_driver_sql("BEGIN IMMEDIATE" if immediate else "BEGIN")


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False)


@contextmanager
def write_transaction(session: Session) -> Iterator[Session]:
    """Run a state change in one BEGIN IMMEDIATE transaction; commit, or roll back on error.

    The session must not have a transaction open yet. Otherwise the earlier BEGIN would already
    have decided the transaction type, and the write lock would not be taken at the start.
    """
    if session.in_transaction():
        raise TransactionAlreadyOpenError(
            "write_transaction() needs a session without an open transaction. "
            "Do the reads inside the write transaction, or use a separate session for them."
        )
    session.connection(execution_options={_BEGIN_IMMEDIATE: True})
    try:
        yield session
        session.commit()
    except BaseException:
        session.rollback()
        raise


def get_db(request: Request) -> Iterator[Session]:
    """FastAPI dependency: one session per request, closed afterwards."""
    factory: sessionmaker[Session] = request.app.state.session_factory
    with factory() as session:
        yield session
