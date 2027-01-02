"""Room expiry (`movie-night-rooms` task 6; 5.1, 5.2, 5.4, 2.5; Property 13; D-68).

A Room is expired when its last Activity is [24] hours old or older. The cleanup loop deletes it,
and a request that finds it deletes it too, in a separate transaction, and answers like an
unknown code.
"""

import itertools
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from app.core.db import write_transaction
from app.services.activity_tracker import ActivityTracker
from app.services.room_expiry import RoomExpiry
from tests.conftest import START, FixedClock
from tests.expiry_support import (
    add_full_room,
    fresh_session_cookies,
    room_exists,
    rows_of_room,
    user_and_session_counts,
)
from tests.room_support import (
    add_outsider,
    add_registered,
    add_room,
    client_for,
    install_routes,
    join,
    join_as,
    room_row,
)

DAY = timedelta(hours=24)
SECOND = timedelta(seconds=1)
_codes = itertools.count(1)


def _next_code() -> str:
    """A fresh, valid Room Code per Hypothesis example: "P" and five digits."""
    return f"P{next(_codes):05d}"


@pytest.fixture
def routes(app: FastAPI, database_path: Path) -> FastAPI:
    install_routes(app, database_path)
    return app


def _expiry(app: FastAPI) -> RoomExpiry:
    expiry: RoomExpiry = app.state.room_expiry
    return expiry


def _all_zero(counts: dict[str, int]) -> bool:
    return all(count == 0 for count in counts.values())


# --- 5.1: the boundary, and what is deleted -----------------------------------------------


def test_req_5_1_room_one_second_before_24_hours_stays(app: FastAPI, clock: FixedClock) -> None:
    """movie-night-rooms 5.1"""
    room = add_full_room(app, "K7Q2PM", "host@example.com")
    clock.advance(DAY - SECOND)
    assert _expiry(app).delete_expired() == 0
    assert all(count > 0 for count in rows_of_room(app, room).values())


def test_req_5_1_room_at_exactly_24_hours_is_deleted_with_every_row(
    app: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 5.1 (BR-16)

    The Room, its Participants, the Guest's data, the Session Preferences with their Inspiration
    Movies, the Group Recommendation with its Ranked Movies, and the Votes are all gone.
    """
    room = add_full_room(app, "K7Q2PM", "host@example.com")
    clock.advance(DAY)
    assert _expiry(app).delete_expired() == 1
    assert rows_of_room(app, room) == {
        "rooms": 0,
        "participants": 0,
        "session_preferences": 0,
        "inspiration_movies": 0,
        "group_recommendations": 0,
        "ranked_movies": 0,
        "votes": 0,
    }


def test_req_5_1_other_rooms_and_registered_users_are_untouched(
    app: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 5.1

    Deleting a Room removes its Participants, not the accounts behind them, and a Room with
    recent Activity stays whole.
    """
    old = add_full_room(app, "K7Q2PM", "old.host@example.com")
    clock.advance(timedelta(hours=1))
    fresh = add_full_room(app, "M3R8TV", "fresh.host@example.com", last_activity_at=clock.now())
    users_before = user_and_session_counts(app)
    clock.advance(DAY - timedelta(hours=1))  # `old` is exactly 24 hours old, `fresh` 23
    assert _expiry(app).delete_expired() == 1
    assert _all_zero(rows_of_room(app, old))
    assert all(count > 0 for count in rows_of_room(app, fresh).values())
    assert user_and_session_counts(app) == users_before


def test_req_5_1_the_room_code_is_no_longer_accepted(app: FastAPI, clock: FixedClock) -> None:
    """movie-night-rooms 5.1: "SHALL stop accepting its Room Code"."""
    add_room(app, "K7Q2PM")
    outsider = add_outsider(app, "new@example.com")
    clock.advance(DAY)
    _expiry(app).delete_expired()
    response = join(client_for(app, outsider), "K7Q2PM")
    assert (response.status_code, response.json()["error"]["code"]) == (404, "ROOM_NOT_FOUND")


# --- 5.2: reading does not postpone expiry, Activity does ----------------------------------


def test_req_5_2_reading_the_room_does_not_postpone_expiry(
    routes: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 5.2

    A read through RoomGuard (the way the Room view of rooms 5 reads) and a repeated join, which
    only returns the existing participation (D-87), are not Activity.
    """
    room_id = add_room(routes, "K7Q2PM")
    member = add_registered(routes, room_id, "ada@example.com")
    client = client_for(routes, member.cookies)
    for _ in range(5):
        clock.advance(timedelta(hours=4))
        assert client.get("/api/test/rooms/K7Q2PM").status_code == 200
        assert join(client, "K7Q2PM").status_code == 200  # existing participation
    _, last_activity_at, _ = room_row(routes, room_id)
    assert last_activity_at == START
    clock.advance(timedelta(hours=4))  # 24 hours since the last Activity
    assert _expiry(routes).delete_expired() == 1
    assert not room_exists(routes, room_id)


def test_req_5_2_activity_postpones_expiry(routes: FastAPI, clock: FixedClock) -> None:
    """movie-night-rooms 5.2: a new join is Activity and starts the 24 hours again."""
    room_id = add_room(routes, "K7Q2PM")
    clock.advance(timedelta(hours=20))
    assert join_as(client_for(routes), "K7Q2PM", "Noa").status_code == 201
    clock.advance(timedelta(hours=20))  # 40 hours after creation, 20 after the join
    assert _expiry(routes).delete_expired() == 0
    assert room_exists(routes, room_id)
    clock.advance(timedelta(hours=4))
    assert _expiry(routes).delete_expired() == 1
    assert not room_exists(routes, room_id)


# --- 5.4 and 2.5: one answer for malformed, unknown and expired codes ----------------------


def _answer(response: object) -> tuple[int, bytes, str | None]:
    return (
        response.status_code,  # type: ignore[attr-defined]
        response.content,  # type: ignore[attr-defined]
        response.headers.get("content-type"),  # type: ignore[attr-defined]
    )


@pytest.mark.parametrize("via", ["join", "read", "change"])
def test_req_5_4_and_2_5_expired_unknown_and_malformed_codes_get_one_identical_answer(
    routes: FastAPI, clock: FixedClock, via: str
) -> None:
    """movie-night-rooms 5.4, 2.5

    Four codes: malformed, unknown, expired and not yet deleted, and already deleted. The status,
    the body and the content type are the same for all four, on a join and on a read and a
    change through RoomGuard, so the answer does not tell whether a code ever existed.
    """
    expired_id = add_room(routes, "K7Q2PM")
    deleted_id = add_room(routes, "M3R8TV")
    expired_member = add_registered(routes, expired_id, "a@example.com")
    deleted_member = add_registered(routes, deleted_id, "b@example.com")
    clock.advance(DAY)
    assert _expiry(routes).delete_if_expired(deleted_id)  # already deleted

    def call(code: str, cookies: dict[str, str]) -> tuple[int, bytes, str | None]:
        client = client_for(routes, cookies)
        if via == "join":
            return _answer(join(client, code))
        if via == "read":
            return _answer(client.get(f"/api/test/rooms/{code}"))
        return _answer(client.post(f"/api/test/rooms/{code}/change"))

    answers = {
        "malformed": call("K7Q-2!", expired_member.cookies),
        "unknown": call("ZZZZZZ", expired_member.cookies),
        "expired": call("K7Q2PM", expired_member.cookies),
        "deleted": call("M3R8TV", deleted_member.cookies),
    }
    assert answers["expired"][0] == 404
    assert (
        answers["expired"][1] == b'{"error":{"code":"ROOM_NOT_FOUND","message":"Room not found."}}'
    )
    assert len(set(answers.values())) == 1, answers


def test_req_5_4_a_request_for_an_expired_room_deletes_it(
    routes: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 5.4, 5.1: the check on access deletes the Room in its own transaction,
    so it is gone before the next cleanup run."""
    room = add_full_room(routes, "K7Q2PM", "host@example.com")
    clock.advance(DAY)
    response = client_for(routes, room.host.cookies).get("/api/test/rooms/K7Q2PM")
    assert response.status_code == 404
    assert _all_zero(rows_of_room(routes, room))


def test_req_5_4_a_guest_of_an_expired_room_gets_404_and_the_room_is_deleted(
    routes: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 5.4 (D-86 (5)): the Guest token still opens the expired Room, so the
    answer is 404; once the Room is deleted the token opens nothing."""
    room = add_full_room(routes, "K7Q2PM", "host@example.com")
    clock.advance(DAY)
    guest = client_for(routes, room.guest.cookies)
    assert guest.get("/api/test/rooms/K7Q2PM").status_code == 404
    assert not room_exists(routes, room.room_id)
    # After deletion the token opens nothing: the Actor is anonymous (D-86 (5)).
    assert guest.get("/api/test/rooms/K7Q2PM").status_code == 401


def test_req_5_4_the_answer_stays_404_when_deleting_fails(
    routes: FastAPI, clock: FixedClock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """movie-night-rooms 5.4: a failing delete does not change the answer."""
    room_id = add_room(routes, "K7Q2PM")
    member = add_registered(routes, room_id, "ada@example.com")
    unknown = client_for(routes, member.cookies).get("/api/test/rooms/ZZZZZZ")
    clock.advance(DAY)

    def broken(_room_id: int) -> bool:
        raise RuntimeError("synthetic failure")

    monkeypatch.setattr(routes.state.room_expiry, "delete_if_expired", broken)
    response = client_for(routes, member.cookies).get("/api/test/rooms/K7Q2PM")
    assert _answer(response) == _answer(unknown)
    assert room_exists(routes, room_id)  # the cleanup loop deletes it later


# --- The expiry condition is inside the DELETE ---------------------------------------------


def test_room_with_activity_just_before_the_delete_is_not_deleted(
    app: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 5.1, 5.2 (D-68)

    The Room was expired when it was read, then got Activity before the delete ran. Because the
    DELETE itself repeats the expiry condition, the Room stays.
    """
    room_id = add_room(app, "K7Q2PM")
    clock.advance(DAY)
    with app.state.session_factory() as db, write_transaction(db):
        ActivityTracker(clock).record(db, room_id)  # Activity now, after the Room was seen expired
    assert _expiry(app).delete_if_expired(room_id) is False
    assert _expiry(app).delete_expired() == 0
    assert room_exists(app, room_id)


# --- Property 13: expiry completeness ------------------------------------------------------

# At most 8 steps of 20 hours: 160 hours, inside the reader's 7-day Session (taste 2.7).
STEP = st.tuples(st.sampled_from(["read", "activity"]), st.integers(min_value=0, max_value=20))


@settings(
    max_examples=40,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(steps=st.lists(STEP, max_size=8), by_request=st.booleans(), extra=st.integers(0, 3600))
def test_property_13_expiry_completeness(
    routes: FastAPI,
    clock: FixedClock,
    steps: list[tuple[str, int]],
    by_request: bool,
    extra: int,
) -> None:
    """movie-night-rooms 5.1, 5.2 (Property 13)

    For any sequence of reads and Activity hours apart, the Room still exists one second before
    24 hours after the last Activity; reads never postpone it. After 24 hours, one cleanup run or
    one request leaves no row of the Room.
    """
    app = routes
    code = _next_code()
    room = add_full_room(app, code, f"{code.lower()}@example.com", last_activity_at=clock.now())
    last_activity = clock.now()
    reader = client_for(app, fresh_session_cookies(app, room.host.participant_id))
    for kind, hours in steps:
        clock.advance(timedelta(hours=hours))
        if kind == "read":
            if clock.now() - last_activity >= DAY:
                break  # the Room is expired; reading it would delete it
            assert reader.get(f"/api/test/rooms/{code}").status_code == 200
        else:
            if clock.now() - last_activity >= DAY:
                break
            with app.state.session_factory() as db, write_transaction(db):
                ActivityTracker(clock).record(db, room.room_id)
            last_activity = clock.now()
    if clock.now() - last_activity < DAY:
        clock.current = last_activity + DAY - SECOND
        assert room_exists(app, room.room_id)
        assert _expiry(app).delete_if_expired(room.room_id) is False
        clock.current = last_activity + DAY + timedelta(seconds=extra)
    if by_request:
        assert reader.get(f"/api/test/rooms/{code}").status_code == 404
    else:
        _expiry(app).delete_expired()
    assert _all_zero(rows_of_room(app, room))
