"""Property 12: a closed Room answers every change with ROOM_CLOSED (`movie-night-rooms` 5.3).

The voting endpoints do not exist yet (group task 5), so the property is tested through
RoomGuard, which every Room change must call inside `write_transaction` (D-86), and through the
join endpoint, the only real change endpoint so far. "Whatever else is wrong" means the checks
after step 6 of the error precedence (role, ownership, other states, value validation, D-35):
the earlier steps (request shape, signed in, Room exists, membership) still come first.
"""

from pathlib import Path

import pytest
from fastapi import FastAPI
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from tests.room_support import (
    add_outsider,
    add_registered,
    add_room,
    client_for,
    install_routes,
    join,
    join_as,
)


@pytest.fixture
def closed_room(
    app: FastAPI, database_path: Path
) -> tuple[FastAPI, dict[str, int | dict[str, str]]]:
    install_routes(app, database_path)
    room_id = add_room(app, "K7Q2PM", state="closed")
    host = add_registered(app, room_id, "host@example.com", host=True)
    member = add_registered(app, room_id, "member@example.com")
    return app, {"host": host.cookies, "member": member.cookies, "member_id": member.participant_id}


@settings(
    max_examples=60, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture]
)
@given(
    as_host=st.booleans(),
    host_only=st.booleans(),
    wrong_participant=st.booleans(),
    collecting_only=st.booleans(),
)
def test_property_12_a_closed_room_answers_every_change_with_room_closed(
    closed_room: tuple[FastAPI, dict[str, int | dict[str, str]]],
    as_host: bool,
    host_only: bool,
    wrong_participant: bool,
    collecting_only: bool,
) -> None:
    """movie-night-rooms 5.3 (Property 12; group-recommendations-and-voting 5.9)

    A non-Host asking for a Host-only action, acting for another Participant, or in a state that
    is otherwise rejected: whatever of these is wrong as well, the answer is 409 ROOM_CLOSED.
    """
    app, people = closed_room
    cookies = people["host"] if as_host else people["member"]
    assert isinstance(cookies, dict)
    params: dict[str, str | int] = {}
    if host_only:
        params["host_only"] = "true"
    if wrong_participant:
        params["participant_id"] = 999_999
    if collecting_only:
        params["collecting_only"] = "true"
    response = client_for(app, cookies).post("/api/test/rooms/K7Q2PM/change", params=params)
    assert (response.status_code, response.json()["error"]["code"]) == (409, "ROOM_CLOSED")


def test_req_5_3_a_closed_room_can_still_be_read(
    closed_room: tuple[FastAPI, dict[str, int | dict[str, str]]],
) -> None:
    """movie-night-rooms 5.3: reading is allowed."""
    app, people = closed_room
    cookies = people["member"]
    assert isinstance(cookies, dict)
    assert client_for(app, cookies).get("/api/test/rooms/K7Q2PM").status_code == 200


@pytest.mark.parametrize("who", ["new-registered", "new-guest"])
def test_req_5_3_joining_a_closed_room_is_room_closed(
    closed_room: tuple[FastAPI, dict[str, int | dict[str, str]]], who: str
) -> None:
    """movie-night-rooms 5.3: a new join is a change."""
    app, _ = closed_room
    if who == "new-registered":
        response = join(client_for(app, add_outsider(app, "new@example.com")), "K7Q2PM")
    else:
        response = join_as(client_for(app), "K7Q2PM", "Noa")
    assert (response.status_code, response.json()["error"]["code"]) == (409, "ROOM_CLOSED")
