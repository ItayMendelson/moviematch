"""GET /api/me and the privacy notice (taste-profile-and-recommendations Requirement 4, 9.3).

The notice screen and its text (4.1 screen part, 4.3, 4.4) come with task 5.3; the block on
Ratings (4.2) comes with task 7.1.
"""

from datetime import timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.auth import Guest, get_actor
from app.models import User
from tests.accounts_support import register, session_token, with_session
from tests.conftest import FixedClock


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app)


@pytest.fixture
def signed_in(client: TestClient) -> TestClient:
    return with_session(client, session_token(register(client)))


def test_req_4_1_new_user_has_not_acknowledged_the_notice(signed_in: TestClient) -> None:
    """taste-profile-and-recommendations 4.1

    The status the notice screen (task 5.3) uses to show the notice before the first Rating.
    """
    body = signed_in.get("/api/me").json()
    assert body["notice_acknowledged"] is False


def test_req_4_1_acknowledging_the_notice_is_recorded(
    app: FastAPI, signed_in: TestClient, clock: FixedClock
) -> None:
    """taste-profile-and-recommendations 4.1"""
    response = signed_in.post("/api/me/privacy-notice")
    assert response.status_code == 200
    assert response.json()["notice_acknowledged"] is True
    assert signed_in.get("/api/me").json()["notice_acknowledged"] is True
    with app.state.session_factory() as db:
        assert db.scalars(select(User.notice_acknowledged_at)).one() == clock.now()


def test_repeated_acknowledgement_keeps_the_first_time(
    app: FastAPI, signed_in: TestClient, clock: FixedClock
) -> None:
    first = clock.now()
    signed_in.post("/api/me/privacy-notice")
    clock.advance(timedelta(hours=1))
    assert signed_in.post("/api/me/privacy-notice").json()["notice_acknowledged"] is True
    with app.state.session_factory() as db:
        assert db.scalars(select(User.notice_acknowledged_at)).one() == first


def test_me_returns_only_id_display_name_and_notice_status(
    app: FastAPI, signed_in: TestClient
) -> None:
    """No invented initialization values before Ratings exist (tasks 7.2, 8.1)."""
    body = signed_in.get("/api/me").json()
    with app.state.session_factory() as db:
        user = db.scalars(select(User)).one()
    assert body == {"id": user.id, "display_name": "Ada", "notice_acknowledged": False}


@pytest.mark.parametrize(
    ("method", "path"), [("get", "/api/me"), ("post", "/api/me/privacy-notice")]
)
def test_req_9_3_guest_on_own_account_data_gets_guest_not_allowed(
    app: FastAPI, client: TestClient, method: str, path: str
) -> None:
    """taste-profile-and-recommendations 9.3

    The Guest Actor comes from a dependency override until `movie-night-rooms` task 2 adds
    the Guest token lookup.
    """
    app.dependency_overrides[get_actor] = lambda: Guest(participations=frozenset({(1, 1)}))
    response = getattr(client, method)(path)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "GUEST_NOT_ALLOWED"
