"""Shared fixtures: a migrated temporary SQLite database, settings, a fixed clock and an app."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from alembic import command
from alembic.config import Config
from argon2 import PasswordHasher
from fastapi import FastAPI
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.db import make_engine, make_session_factory
from app.core.rate_limit import SlidingWindowLimiter
from app.main import create_app
from app.services.passwords import PasswordHashing

BACKEND_DIR = Path(__file__).resolve().parents[1]
FRONTEND_ORIGIN = "http://frontend.test:8080"
START = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)


class FixedClock:
    def __init__(self, start: datetime) -> None:
        self.current = start

    def now(self) -> datetime:
        return self.current

    def advance(self, delta: timedelta) -> None:
        self.current += delta


def alembic_config(database_url: str) -> Config:
    config = Config()  # no ini file, so Alembic does not reconfigure logging during tests
    config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    config.set_main_option("sqlalchemy.url", database_url)
    return config


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    return tmp_path / "moviematch-test.db"


@pytest.fixture
def database_url(database_path: Path) -> str:
    url = f"sqlite:///{database_path.as_posix()}"
    command.upgrade(alembic_config(url), "head")
    return url


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = make_engine(database_url)
    yield engine
    engine.dispose()


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(START)


@pytest.fixture
def settings(database_url: str) -> Settings:
    return Settings(database_url=database_url, frontend_origin=FRONTEND_ORIGIN)


class FakeMonotonic:
    """A settable monotonic clock for the rate limiters."""

    def __init__(self) -> None:
        self.value = 1000.0

    def __call__(self) -> float:
        return self.value


def fast_password_hashing() -> PasswordHashing:
    """Still argon2id, with the lowest cost, so the account tests run quickly. At least one test
    uses the production settings (`test_passwords.py`, `test_register.py`)."""
    return PasswordHashing(PasswordHasher(time_cost=1, memory_cost=8, parallelism=1))


@pytest.fixture
def monotonic() -> FakeMonotonic:
    return FakeMonotonic()


@pytest.fixture
def app(settings: Settings, clock: FixedClock, monotonic: FakeMonotonic) -> Iterator[FastAPI]:
    app = create_app(
        settings,
        clock=clock,
        password_hashing=fast_password_hashing(),
        sign_in_rate_limiter=SlidingWindowLimiter(5, 600, clock=monotonic),
        join_rate_limiter=SlidingWindowLimiter(11, 60, clock=monotonic),
    )
    yield app
    app.state.engine.dispose()


@pytest.fixture(autouse=True)
def no_live_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Automated tests never reach a real server (`testing-approach.md`, Mocking the provider).

    `httpx.MockTransport` and the FastAPI test client use other transports, so they still work.
    A `TmdbProvider` built without a mock transport fails here instead of calling TMDB.
    """

    def blocked(self: httpx.HTTPTransport, request: httpx.Request) -> httpx.Response:
        raise AssertionError("A live network request was attempted in a test.")

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", blocked)


@pytest.fixture
def session_factory(engine: Engine) -> sessionmaker[Session]:
    return make_session_factory(engine)
