"""core/auth: Sessions and Actor resolution (security-privacy.md, D-33, D-64).

The endpoints here exist only in the tests. Sign-in, sign-out and the account endpoints come
with task 5, so these tests check the shared mechanism they will use.
"""

import sqlite3
from collections.abc import Sequence
from datetime import timedelta
from pathlib import Path
from typing import Annotated

import pytest
from fastapi import Depends, FastAPI, Response
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import (
    SESSION_COOKIE,
    Actor,
    Guest,
    RegisteredUser,
    create_session,
    delete_session,
    get_actor,
    hash_token,
    require_registered_user,
    set_session_cookie,
)
from app.core.config import Settings
from app.core.db import get_db, write_transaction
from app.main import create_app
from app.models import User, UserSession
from tests.conftest import START, FixedClock

SEVEN_DAYS = timedelta(days=7)
ONE_SECOND = timedelta(seconds=1)
FAKE_HASH = "not-a-real-argon2-hash"

ActorDep = Annotated[Actor, Depends(get_actor)]
DbDep = Annotated[Session, Depends(get_db)]


def _add_user(app: FastAPI, email: str = "ada@example.test") -> int:
    with app.state.session_factory() as db, write_transaction(db):
        user = User(email=email, display_name="Ada", password_hash=FAKE_HASH, created_at=START)
        db.add(user)
        db.flush()
        return user.id


def _sign_in(app: FastAPI, user_id: int) -> str:
    """Create a Session the way sign-in will (task 5.1)."""
    with app.state.session_factory() as db, write_transaction(db):
        return create_session(db, user_id, app.state.clock.now(), days=7)


def _install_routes(app: FastAPI) -> None:
    @app.get("/api/test/me")
    def me(actor: ActorDep) -> dict[str, int]:
        user = require_registered_user(actor)
        return {"user_id": user.user_id}

    @app.get("/api/test/actor")
    def which_actor(actor: ActorDep) -> dict[str, str]:
        return {"actor": type(actor).__name__}


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    _install_routes(app)
    return TestClient(app)


def _get_me(client: TestClient, token: str | None) -> tuple[int, dict[str, object]]:
    client.cookies.clear()
    if token:
        client.cookies.set(SESSION_COOKIE, token)
    response = client.get("/api/test/me")
    return response.status_code, response.json()


def test_req_2_4_request_without_session_gets_not_signed_in(client: TestClient) -> None:
    """taste-profile-and-recommendations 2.4"""
    status, body = _get_me(client, None)
    assert status == 401
    assert body == {"error": {"code": "NOT_SIGNED_IN", "message": "Please sign in."}}


def test_req_2_4_unknown_session_token_gets_not_signed_in(client: TestClient) -> None:
    """taste-profile-and-recommendations 2.4"""
    status, body = _get_me(client, "not-a-real-token")
    assert status == 401
    assert body["error"]["code"] == "NOT_SIGNED_IN"  # type: ignore[index]


def test_valid_session_gives_the_registered_user(app: FastAPI, client: TestClient) -> None:
    user_id = _add_user(app)
    status, body = _get_me(client, _sign_in(app, user_id))
    assert status == 200
    assert body == {"user_id": user_id}


def test_req_2_7_session_is_valid_at_seven_days_and_rejected_one_second_later(
    app: FastAPI, client: TestClient, clock: FixedClock
) -> None:
    """taste-profile-and-recommendations 2.7, 2.6

    "Started more than [7] days ago": at exactly 7 days the Session is still valid.
    """
    token = _sign_in(app, _add_user(app))
    clock.advance(SEVEN_DAYS)
    assert _get_me(client, token)[0] == 200
    clock.advance(ONE_SECOND)
    status, body = _get_me(client, token)
    assert status == 401
    assert body["error"]["code"] == "NOT_SIGNED_IN"  # type: ignore[index]


def test_session_days_setting_sets_the_expiry(database_url: str, clock: FixedClock) -> None:
    settings = Settings(database_url=database_url, frontend_origin="http://x.test", session_days=2)
    app = create_app(settings, clock=clock)
    user_id = _add_user(app)
    with app.state.session_factory() as db, write_transaction(db):
        create_session(db, user_id, clock.now(), days=app.state.settings.session_days)
    with app.state.session_factory() as db:
        row = db.scalars(select(UserSession)).one()
    assert row.expires_at - row.created_at == timedelta(days=2)
    app.state.engine.dispose()


def test_deleted_session_no_longer_grants_access(app: FastAPI, client: TestClient) -> None:
    """The mechanism that sign-out (2.2, task 5.1) and account deletion (3.1) will use."""
    token = _sign_in(app, _add_user(app))
    with app.state.session_factory() as db, write_transaction(db):
        delete_session(db, token)
    assert _get_me(client, token)[0] == 401


def test_only_the_token_hash_is_stored(app: FastAPI) -> None:
    token = _sign_in(app, _add_user(app))
    with app.state.session_factory() as db:
        row = db.scalars(select(UserSession)).one()
    assert row.token_hash == hash_token(token)
    assert row.token_hash != token


def test_resolving_an_expired_session_does_not_delete_it(
    app: FastAPI, client: TestClient, clock: FixedClock
) -> None:
    token = _sign_in(app, _add_user(app))
    clock.advance(SEVEN_DAYS + ONE_SECOND)
    assert _get_me(client, token)[0] == 401
    with app.state.session_factory() as db:
        assert db.scalars(select(UserSession)).one().token_hash == hash_token(token)


def test_create_session_deletes_only_that_users_expired_sessions(
    app: FastAPI, clock: FixedClock
) -> None:
    ada = _add_user(app, "ada@example.test")
    bob = _add_user(app, "bob@example.test")
    ada_old = _sign_in(app, ada)
    bob_old = _sign_in(app, bob)
    clock.advance(SEVEN_DAYS - ONE_SECOND)
    ada_recent = _sign_in(app, ada)
    clock.advance(2 * ONE_SECOND)  # ada_old and bob_old are now expired, ada_recent is not
    ada_new = _sign_in(app, ada)
    with app.state.session_factory() as db:
        hashes = set(db.scalars(select(UserSession.token_hash)))
    assert hashes == {hash_token(t) for t in (bob_old, ada_recent, ada_new)}
    assert hash_token(ada_old) not in hashes


def test_create_session_requires_a_write_transaction(app: FastAPI) -> None:
    user_id = _add_user(app)
    with app.state.session_factory() as db, pytest.raises(RuntimeError, match="write_transaction"):
        create_session(db, user_id, START, days=7)


def test_req_9_3_guest_on_an_account_endpoint_gets_guest_not_allowed(
    app: FastAPI, client: TestClient
) -> None:
    """taste-profile-and-recommendations 9.3

    Until movie-night-rooms task 2 adds the Guest lookup, the Guest Actor comes from a
    dependency override (tasks.md 2.2).
    """
    app.dependency_overrides[get_actor] = lambda: Guest(participations=frozenset({(1, 1)}))
    response = client.get("/api/test/me")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "GUEST_NOT_ALLOWED"


def test_guest_lookup_hook_gives_a_guest(database_url: str, clock: FixedClock) -> None:
    seen: list[list[str]] = []

    def lookup(_db: Session, tokens: Sequence[str]) -> frozenset[tuple[int, int]]:
        seen.append(list(tokens))
        return frozenset({(7, 42)}) if "guest-token" in tokens else frozenset()

    settings = Settings(database_url=database_url, frontend_origin="http://x.test")
    app = create_app(settings, clock=clock, guest_lookup=lookup)
    _install_routes(app)
    client = TestClient(app, cookies={"mm_guest_ABC123": "guest-token"})
    response = client.get("/api/test/actor")
    assert response.json() == {"actor": "Guest"}
    assert seen == [["guest-token"]]
    app.state.engine.dispose()


def test_without_the_lookup_a_guest_cookie_is_anonymous(client: TestClient) -> None:
    client.cookies.set("mm_guest_ABC123", "guest-token")
    response = client.get("/api/test/actor")
    assert response.json() == {"actor": "Anonymous"}


def test_a_valid_session_beats_a_guest_token(database_url: str, clock: FixedClock) -> None:
    settings = Settings(database_url=database_url, frontend_origin="http://x.test")
    app = create_app(settings, clock=clock, guest_lookup=lambda _db, _t: frozenset({(1, 1)}))
    _install_routes(app)
    token = _sign_in(app, _add_user(app))
    client = TestClient(app, cookies={SESSION_COOKIE: token, "mm_guest_ABC123": "guest-token"})
    response = client.get("/api/test/actor")
    assert response.json() == {"actor": "RegisteredUser"}
    app.state.engine.dispose()


@pytest.mark.parametrize("secure", [False, True])
def test_req_11_2_session_cookie_is_httponly_and_samesite_lax(app: FastAPI, secure: bool) -> None:
    """taste-profile-and-recommendations 11.2

    `set_session_cookie` is the only code that sets `mm_session`. Sign-in uses it from task 5.1.
    """

    @app.post("/api/test/cookie")
    def cookie(response: Response) -> dict[str, bool]:
        set_session_cookie(response, "token-value", days=7, secure=secure)
        return {"ok": True}

    header = TestClient(app).post("/api/test/cookie").headers["set-cookie"]
    attributes = {part.strip().split("=")[0].lower(): part.strip() for part in header.split(";")}
    assert header.startswith(f"{SESSION_COOKIE}=token-value")
    assert "httponly" in attributes
    assert attributes["samesite"].lower() == "samesite=lax"
    assert attributes["path"] == "Path=/"
    assert ("secure" in attributes) is secure


def test_endpoint_that_resolves_the_actor_then_writes_holds_the_write_lock(
    app: FastAPI, database_path: Path
) -> None:
    """A real request: get_actor reads with its own session, so write_transaction on the
    request's session starts a fresh BEGIN IMMEDIATE and holds the lock before any write."""

    @app.post("/api/test/write")
    def write(actor: ActorDep, db: DbDep) -> dict[str, bool]:
        require_registered_user(actor)
        with write_transaction(db):
            other = sqlite3.connect(database_path, timeout=0, isolation_level=None)
            try:
                other.execute("BEGIN IMMEDIATE")
                other.execute("ROLLBACK")
                locked = False
            except sqlite3.OperationalError:
                locked = True
            finally:
                other.close()
        return {"locked": locked}

    token = _sign_in(app, _add_user(app))
    response = TestClient(app, cookies={SESSION_COOKIE: token}).post("/api/test/write")
    assert response.status_code == 200
    assert response.json() == {"locked": True}


def test_registered_user_actor_type() -> None:
    assert require_registered_user(RegisteredUser(user_id=1, session_id=2)).user_id == 1
