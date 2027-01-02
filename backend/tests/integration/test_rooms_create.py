"""Creating a Room (`movie-night-rooms` 3.1, Requirement 1; D-87).

Real endpoints, real rows, real cookies. Names and addresses are synthetic.
"""

import re
from datetime import timedelta

import pytest
from fastapi import FastAPI

from app.core.auth import RegisteredUser, get_actor
from app.models import Participant
from app.services.activity_tracker import ActivityTracker
from app.services.guest_identity import GuestIdentityService
from app.services.room_codes import RoomCodeGenerator
from app.services.room_guard import RoomGuard
from app.services.room_service import RoomService
from tests.conftest import START, FixedClock
from tests.room_support import (
    add_guest,
    add_outsider,
    add_room,
    client_for,
    create_room,
    error,
    join_as,
    participant_rows,
    room_count,
    room_id_of,
    room_row,
)

CODE_FORMAT = re.compile(r"^[0-9A-HJKMNP-TV-Z]{6}$")  # Crockford Base32, 6 characters
DAY = timedelta(days=1)


def test_req_1_1_a_registered_user_creates_a_collecting_room_and_becomes_its_host(
    app: FastAPI,
) -> None:
    """movie-night-rooms 1.1"""
    cookies = add_outsider(app, "dana@example.com", "Dana")

    response = create_room(client_for(app, cookies))

    assert response.status_code == 201
    body = response.json()
    assert set(body) == {"code", "participant_id"}
    assert CODE_FORMAT.match(body["code"])
    room_id = room_id_of(app, body["code"])
    assert room_row(app, room_id) == (1, START, "collecting")
    (host,) = participant_rows(app, room_id)
    assert host.id == body["participant_id"]
    assert host.is_host is True
    assert host.user_id is not None
    assert host.display_name == "Dana"  # the account name
    assert host.guest_token_hash is None
    assert host.joined_at == START


def test_req_1_3_every_room_has_exactly_one_host_also_after_others_join(app: FastAPI) -> None:
    """movie-night-rooms 1.3"""
    host_cookies = add_outsider(app, "dana@example.com", "Dana")
    other_cookies = add_outsider(app, "omer@example.com", "Omer")
    codes = [create_room(client_for(app, host_cookies)).json()["code"] for _ in range(2)]
    assert codes[0] != codes[1]

    assert (
        client_for(app, other_cookies).post(f"/api/rooms/{codes[0]}/participants").status_code
        == 201
    )
    assert join_as(client_for(app), codes[0], "Gal").status_code == 201

    for code in codes:
        rows = participant_rows(app, room_id_of(app, code))
        assert sum(1 for row in rows if row.is_host) == 1
    first = participant_rows(app, room_id_of(app, codes[0]))
    assert len(first) == 3
    assert [row.display_name for row in first if row.is_host] == ["Dana"]


def test_req_1_4_a_guest_cannot_create_a_room(app: FastAPI) -> None:
    """movie-night-rooms 1.4"""
    host = add_outsider(app, "dana@example.com", "Dana")
    code = create_room(client_for(app, host)).json()["code"]
    guest = client_for(app)
    assert join_as(guest, code, "Gal").status_code == 201  # the client keeps the Guest cookie
    assert room_count(app) == 1

    response = create_room(guest)

    assert error(response) == (403, "GUEST_CANNOT_CREATE_ROOM")
    assert room_count(app) == 1


def test_req_1_5_a_request_without_a_valid_session_is_not_signed_in(
    app: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 1.5"""
    cookies = add_outsider(app, "dana@example.com", "Dana")

    assert error(create_room(client_for(app))) == (401, "NOT_SIGNED_IN")
    garbage = {"mm_session": "not-a-real-token", "mm_guest_AAAAAA": "not-a-real-token"}
    assert error(create_room(client_for(app, garbage))) == (401, "NOT_SIGNED_IN")
    clock.advance(7 * DAY + timedelta(seconds=1))  # the Session has ended
    assert error(create_room(client_for(app, cookies))) == (401, "NOT_SIGNED_IN")
    assert room_count(app) == 0


def test_req_1_5_a_user_deleted_after_the_session_was_read_gets_401_not_500(
    app: FastAPI,
) -> None:
    """movie-night-rooms 1.5 (D-87): the Actor names a user whose row is already gone."""
    app.dependency_overrides[get_actor] = lambda: RegisteredUser(user_id=99999, session_id=1)

    response = create_room(client_for(app))

    assert error(response) == (401, "NOT_SIGNED_IN")
    assert room_count(app) == 0


@pytest.mark.parametrize("who", ["anonymous", "guest", "registered"])
@pytest.mark.parametrize("body", [{"color": "red"}, {"display_name": "Dana"}, []])
def test_req_1_6_an_unknown_field_gives_400_before_401_or_403(
    app: FastAPI, who: str, body: object
) -> None:
    """movie-night-rooms 1.6 (D-35: request shape comes before sign-in and Actor type)"""
    if who == "registered":
        client = client_for(app, add_outsider(app, "dana@example.com"))
    elif who == "guest":
        room_id = add_room(app, "AAAAAA")
        client = client_for(app, add_guest(app, room_id, "AAAAAA").cookies)
    else:
        client = client_for(app)
    rooms_before = room_count(app)

    response = client.post("/api/rooms", json=body)

    assert error(response) == (400, "INVALID_INPUT")
    assert room_count(app) == rooms_before


def test_req_1_6_a_body_that_is_not_json_gives_400_and_an_empty_object_is_allowed(
    app: FastAPI,
) -> None:
    """movie-night-rooms 1.6"""
    client = client_for(app, add_outsider(app, "dana@example.com"))

    broken = client.post(
        "/api/rooms", content=b"{oops", headers={"Content-Type": "application/json"}
    )
    empty_object = client.post("/api/rooms", json={})

    assert error(broken) == (400, "INVALID_INPUT")
    assert empty_object.status_code == 201


def test_req_1_8_running_out_of_code_draws_writes_nothing_and_answers_500(
    app: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 1.8 (D-95, D-87): every draw collides, so the creation fails whole."""
    add_room(app, "000000")
    app.state.room_service = RoomService(
        app.state.session_factory,
        RoomGuard(clock),
        ActivityTracker(clock),
        RoomCodeGenerator(choice=lambda alphabet: "0"),
        GuestIdentityService(),
        clock,
    )
    client = client_for(app, add_outsider(app, "dana@example.com"))

    response = create_room(client)

    assert error(response) == (500, "INTERNAL_ERROR")
    assert room_count(app) == 1  # only the Room that was there before
    with app.state.session_factory() as db:
        assert db.query(Participant).count() == 0
