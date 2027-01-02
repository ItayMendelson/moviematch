"""Accounts keep working while the Movie Data Provider is down (taste 10.3)."""

from collections.abc import Iterator
from pathlib import Path

from alembic import command
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from tests.accounts_support import register, session_token, sign_in, with_session
from tests.conftest import FixedClock, alembic_config, fast_password_hashing
from tests.providers_support import CountingProvider


def _app(tmp_path: Path, name: str, provider: CountingProvider, clock: FixedClock) -> FastAPI:
    url = f"sqlite:///{(tmp_path / name).as_posix()}"
    command.upgrade(alembic_config(url), "head")
    settings = Settings(database_url=url, frontend_origin="http://x.example.com")
    return create_app(
        settings, clock=clock, provider=provider, password_hashing=fast_password_hashing()
    )


def _flow(app: FastAPI) -> Iterator[tuple[str, int, object]]:
    """Register, sign out, sign in, sign out; yields each status and body."""
    client = TestClient(app)
    response = register(client)
    yield "register", response.status_code, response.json()
    response = with_session(client, session_token(response)).post("/api/auth/sign-out")
    yield "sign-out", response.status_code, response.content
    response = sign_in(with_session(client, None))
    yield "sign-in", response.status_code, response.json()
    response = with_session(client, session_token(response)).post("/api/auth/sign-out")
    yield "sign-out again", response.status_code, response.content


def test_req_10_3_register_sign_in_and_sign_out_work_while_the_provider_is_down(
    tmp_path: Path, clock: FixedClock
) -> None:
    """taste-profile-and-recommendations 10.3

    The same requests give the same responses with a failing and a working provider, and
    neither app calls the provider. Account deletion is added by task 10.
    """
    down = CountingProvider()
    down.fail = True
    up = CountingProvider()
    down_app = _app(tmp_path, "down.db", down, clock)
    up_app = _app(tmp_path, "up.db", up, clock)
    try:
        with_provider_down = list(_flow(down_app))
        assert with_provider_down == list(_flow(up_app))
        assert [status for _, status, _ in with_provider_down] == [201, 204, 200, 204]
        assert down.count() == 0
        assert up.count() == 0
    finally:
        down_app.state.engine.dispose()
        up_app.state.engine.dispose()
