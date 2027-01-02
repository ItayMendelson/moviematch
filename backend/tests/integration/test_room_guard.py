"""RoomGuard (`movie-night-rooms` task 2): error precedence steps 2 and 4 to 8 (D-35, D-86).

The routes exist only in the tests (`tests/room_support.py`). Rooms, Participants, Sessions and
Guest tokens are real rows and real cookies; the clock is fixed.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import delete, event

from app.core.auth import Guest
from app.core.errors import AppError
from app.models import Participant, Room
from app.services.room_guard import RoomGuard, StateRejection
from tests.conftest import START, FixedClock
from tests.room_support import (
    GUEST_NAME,
    Member,
    add_guest,
    add_outsider,
    add_registered,
    add_room,
    install_routes,
    room_row,
    set_state,
)

ONE_SECOND = timedelta(seconds=1)
DAY = timedelta(hours=24)
CODE_A, CODE_B = "AAAAAA", "BBBBBB"
NOT_FOUND = {"error": {"code": "ROOM_NOT_FOUND", "message": "Room not found."}}


@dataclass
class World:
    app: FastAPI
    room_a: int
    room_b: int
    host: Member
    member: Member
    guest_a: Member
    guest_b: Member
    outsider: dict[str, str]

    def call(
        self, method: str, path: str, cookies: dict[str, str] | None = None, **params: Any
    ) -> tuple[int, dict[str, object]]:
        client = TestClient(self.app, cookies=cookies or {})
        response = client.request(method, path, params={k: str(v) for k, v in params.items()})
        return response.status_code, response.json()

    def read(self, cookies: dict[str, str] | None, code: str = CODE_A) -> tuple[int, str | None]:
        status, body = self.call("GET", f"/api/test/rooms/{code}", cookies)
        return status, _code(body)

    def change(
        self, cookies: dict[str, str] | None, code: str = CODE_A, **params: Any
    ) -> tuple[int, str | None]:
        status, body = self.call("POST", f"/api/test/rooms/{code}/change", cookies, **params)
        return status, _code(body)


def _code(body: dict[str, object]) -> str | None:
    error = body.get("error")
    return error["code"] if isinstance(error, dict) else None


@pytest.fixture
def world(app: FastAPI, database_path: Path) -> World:
    install_routes(app, database_path)
    room_a, room_b = add_room(app, CODE_A), add_room(app, CODE_B)
    return World(
        app=app,
        room_a=room_a,
        room_b=room_b,
        host=add_registered(app, room_a, "host@example.test", host=True),
        member=add_registered(app, room_a, "member@example.test"),
        guest_a=add_guest(app, room_a, CODE_A),
        guest_b=add_guest(app, room_b, CODE_B, "Other Guest"),
        outsider=add_outsider(app, "outsider@example.test"),
    )


# --- who may read and change (steps 2 and 5) ---------------------------------------------------


@pytest.mark.parametrize("verb", ["read", "change"])
def test_participants_pass_and_others_are_rejected(world: World, verb: str) -> None:
    """movie-night-rooms 4.4, 4.5, 4.6"""
    act: Callable[..., tuple[int, str | None]] = getattr(world, verb)
    assert act(world.host.cookies)[0] == 200
    assert act(world.member.cookies)[0] == 200
    assert act(world.guest_a.cookies)[0] == 200
    assert act(world.outsider) == (403, "NOT_A_PARTICIPANT")  # 4.4
    assert act(world.guest_b.cookies) == (403, "NOT_A_PARTICIPANT")  # 4.6
    assert act(None) == (401, "NOT_SIGNED_IN")  # 4.5


def test_a_guest_token_on_an_account_endpoint_gets_guest_not_allowed(world: World) -> None:
    """movie-night-rooms 4.8"""
    status, body = world.call("GET", "/api/test/account", world.guest_a.cookies)
    assert (status, _code(body)) == (403, "GUEST_NOT_ALLOWED")


def test_a_participant_removed_after_the_actor_was_read_is_not_a_participant(
    world: World,
) -> None:
    """movie-night-rooms 4.4: the Guest pairs in the Actor come from an earlier session, so
    the guard loads the row again."""
    stale = Guest(participations=frozenset({(world.room_a, world.guest_a.participant_id)}))
    guard = RoomGuard(world.app.state.clock)
    with world.app.state.session_factory() as db:
        assert guard.check(db, CODE_A, stale).participant.id == world.guest_a.participant_id
    with world.app.state.session_factory() as db, db.begin():
        db.execute(delete(Participant).where(Participant.id == world.guest_a.participant_id))
    with world.app.state.session_factory() as db, pytest.raises(AppError) as caught:
        guard.check(db, CODE_A, stale)
    assert (caught.value.status, caught.value.code) == (403, "NOT_A_PARTICIPANT")


def test_a_guest_gets_404_for_an_expired_room_and_401_after_its_deletion(
    world: World, clock: FixedClock
) -> None:
    """movie-night-rooms 5.4, D-86: a Guest of an expired Room that still exists gets 404, and
    once the Room is deleted the token opens nothing, so the Actor is anonymous."""
    clock.advance(DAY)
    assert world.read(world.guest_a.cookies) == (404, "ROOM_NOT_FOUND")
    with world.app.state.session_factory() as db, db.begin():
        db.execute(delete(Room).where(Room.id == world.room_a))
    assert world.read(world.guest_a.cookies) == (401, "NOT_SIGNED_IN")


# --- precedence (D-35) -------------------------------------------------------------------------


def test_sign_in_is_checked_before_the_room_exists(world: World) -> None:
    assert world.read(None, "ZZZZZZ") == (401, "NOT_SIGNED_IN")


def test_the_room_must_exist_before_membership_is_checked(world: World) -> None:
    assert world.read(world.outsider, "ZZZZZZ") == (404, "ROOM_NOT_FOUND")


def test_membership_is_checked_before_a_closed_room(world: World) -> None:
    set_state(world.app, world.room_a, "closed")
    assert world.change(world.outsider) == (403, "NOT_A_PARTICIPANT")


@pytest.mark.parametrize(
    "params",
    [
        {"host_only": True},
        {"participant_id": 999},
        {"collecting_only": True},
        {"host_only": True, "participant_id": 999, "collecting_only": True},
    ],
)
def test_closed_wins_over_every_other_state_check(world: World, params: dict[str, Any]) -> None:
    """movie-night-rooms 5.3, group-recommendations-and-voting 5.9"""
    set_state(world.app, world.room_a, "closed")
    assert world.change(world.member.cookies, **params) == (409, "ROOM_CLOSED")


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({"host_only": True, "participant_id": 999, "collecting_only": True}, "HOST_ONLY"),
        ({"participant_id": 999, "collecting_only": True}, "FORBIDDEN"),
        ({"collecting_only": True}, "ROOM_NOT_COLLECTING"),
    ],
)
def test_host_only_then_forbidden_then_room_state(
    world: World, params: dict[str, Any], expected: str
) -> None:
    set_state(world.app, world.room_a, "voting")
    assert world.change(world.member.cookies, **params) == (
        409 if expected == "ROOM_NOT_COLLECTING" else 403,
        expected,
    )


def test_an_allowed_state_and_the_right_participant_pass(world: World) -> None:
    status, _ = world.change(
        world.member.cookies, participant_id=world.member.participant_id, collecting_only=True
    )
    assert status == 200
    assert world.change(world.host.cookies, host_only=True)[0] == 200


def test_closed_cannot_be_listed_as_a_rejected_state(world: World) -> None:
    guard = RoomGuard(world.app.state.clock)
    with world.app.state.session_factory() as db, pytest.raises(ValueError):
        guard.check(
            db,
            CODE_A,
            Guest(participations=frozenset()),
            rejected_states={"closed": StateRejection("X", "x")},
        )


# --- a closed Room can still be read -----------------------------------------------------------


def test_a_closed_room_can_still_be_read(world: World) -> None:
    """movie-night-rooms 5.3"""
    set_state(world.app, world.room_a, "closed")
    for cookies in (world.host.cookies, world.member.cookies, world.guest_a.cookies):
        assert world.read(cookies)[0] == 200
    assert world.read(world.outsider) == (403, "NOT_A_PARTICIPANT")


# --- expiry ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("age", "status"),
    [(DAY - ONE_SECOND, 200), (DAY, 404), (DAY + ONE_SECOND, 404)],
)
@pytest.mark.parametrize("verb", ["read", "change"])
def test_a_room_expires_at_exactly_24_hours_of_inactivity(
    world: World, clock: FixedClock, age: timedelta, status: int, verb: str
) -> None:
    """movie-night-rooms 5.4"""
    clock.advance(age)
    assert getattr(world, verb)(world.host.cookies)[0] == status


def test_reads_do_not_postpone_expiry(world: World, clock: FixedClock) -> None:
    """movie-night-rooms 5.4"""
    clock.advance(DAY - ONE_SECOND)
    assert world.read(world.host.cookies)[0] == 200
    clock.advance(ONE_SECOND)
    assert world.read(world.host.cookies) == (404, "ROOM_NOT_FOUND")


def test_a_change_postpones_expiry_by_24_hours(world: World, clock: FixedClock) -> None:
    """movie-night-rooms 5.4"""
    clock.advance(timedelta(hours=1))
    assert world.change(world.host.cookies)[0] == 200
    clock.advance(DAY - ONE_SECOND)
    assert world.read(world.host.cookies)[0] == 200
    clock.advance(ONE_SECOND)
    assert world.read(world.host.cookies) == (404, "ROOM_NOT_FOUND")


@pytest.mark.parametrize("actor", ["user", "guest"])
def test_malformed_unknown_and_expired_codes_give_identical_answers(
    world: World, actor: str
) -> None:
    """movie-night-rooms 5.4 (the answer defined in 2.5)"""
    add_room(world.app, "EEEEEE", last_activity_at=START - DAY)  # expired, still stored
    cookies = world.host.cookies if actor == "user" else world.guest_a.cookies
    codes = ["ABC", "AAAAAAA", "ÄÄÄÄÄÄ", "AAA AAA", "UUUUUU", "ZZZZZZ", "EEEEEE"]
    for code in codes:
        assert world.call("GET", f"/api/test/rooms/{code}", cookies) == (404, NOT_FOUND), code
        assert world.call("POST", f"/api/test/rooms/{code}/change", cookies) == (404, NOT_FOUND)


def test_a_lowercase_padded_code_matches(world: World) -> None:
    assert world.read(world.host.cookies, "%20aaaaaa%20")[0] == 200


def test_find_live_room_needs_no_membership_and_serves_a_closed_room(world: World) -> None:
    """The join path: step 4 alone, without step 5 or step 6."""
    set_state(world.app, world.room_a, "closed")
    status, body = world.call("GET", f"/api/test/rooms/{CODE_A}/find")
    assert (status, body["state"]) == (200, "closed")
    assert world.call("GET", "/api/test/rooms/ZZZZZZ/find") == (404, NOT_FOUND)
    assert world.call("GET", "/api/test/rooms/ABC/find") == (404, NOT_FOUND)


# --- no side effects of a read or a rejected change --------------------------------------------


def test_the_guard_issues_no_write_statements(world: World) -> None:
    statements: list[str] = []

    @event.listens_for(world.app.state.engine, "before_cursor_execute")
    def capture(_c: object, _cur: object, statement: str, *_a: object) -> None:
        statements.append(statement.split(None, 1)[0].upper())

    guard = RoomGuard(world.app.state.clock)
    with world.app.state.session_factory() as db:
        actor = Guest(participations=frozenset({(world.room_a, world.guest_a.participant_id)}))
        guard.check(db, CODE_A, actor, change=True)
    assert "SELECT" in statements
    assert set(statements) <= {"BEGIN", "SELECT"}  # no INSERT, UPDATE or DELETE


def test_a_read_and_rejected_changes_leave_version_and_activity_unchanged(world: World) -> None:
    before = room_row(world.app, world.room_a)
    world.read(world.host.cookies)
    world.read(world.outsider)
    world.change(world.outsider)
    world.change(world.member.cookies, host_only=True)
    world.change(world.member.cookies, participant_id=999)
    set_state(world.app, world.room_a, "voting")
    world.change(world.member.cookies, collecting_only=True)
    set_state(world.app, world.room_a, "closed")
    world.change(world.member.cookies)
    assert room_row(world.app, world.room_a)[:2] == before[:2]


def test_a_change_after_a_rolled_back_change_sees_no_trace(world: World, clock: FixedClock) -> None:
    before = room_row(world.app, world.room_a)
    clock.advance(timedelta(minutes=5))
    assert world.change(world.host.cookies, fail_after=True) == (400, "INVALID_INPUT")
    assert room_row(world.app, world.room_a) == before


# --- transactions (D-86) -----------------------------------------------------------------------


def test_a_change_holds_the_write_lock_after_the_guard(world: World) -> None:
    """Another connection cannot write between the guard and the end of the change."""
    status, body = world.call("POST", f"/api/test/rooms/{CODE_A}/lock-probe", world.host.cookies)
    assert (status, body) == (200, {"locked": True})


def test_the_second_check_catches_a_room_closed_after_the_early_check(
    app: FastAPI, database_path: Path
) -> None:
    room_id = add_room(app, CODE_A)
    host = add_registered(app, room_id, "host@example.test", host=True)
    install_routes(app, database_path, between_checks=lambda: set_state(app, room_id, "closed"))
    before = room_row(app, room_id)
    response = TestClient(app, cookies=host.cookies).post(f"/api/test/rooms/{CODE_A}/two-stage")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "ROOM_CLOSED"
    assert room_row(app, room_id) == (before[0], before[1], "closed")


# --- no token or name in logs ------------------------------------------------------------------


def test_no_token_or_display_name_reaches_the_logs_or_the_responses(
    world: World, caplog: pytest.LogCaptureFixture
) -> None:
    """movie-night-rooms 7.5 is covered by the join task; this checks the guard's own paths."""
    caplog.set_level("DEBUG")
    secrets = [
        world.guest_a.cookies[f"mm_guest_{CODE_A}"],
        world.guest_b.cookies[f"mm_guest_{CODE_B}"],
        "Other Guest",
        GUEST_NAME,
    ]
    bodies: list[str] = []
    for cookies in (world.guest_a.cookies, world.guest_b.cookies, world.outsider, None):
        for path in (CODE_A, "ZZZZZZ", "bad code"):
            response = TestClient(world.app, cookies=cookies or {}).get(f"/api/test/rooms/{path}")
            bodies.append(response.text)
            TestClient(world.app, cookies=cookies or {}).post(f"/api/test/rooms/{path}/change")
    set_state(world.app, world.room_a, "closed")
    world.change(world.guest_a.cookies)
    logs = "\n".join(record.getMessage() for record in caplog.records)
    for secret in secrets:
        assert secret not in logs
        assert all(secret not in body for body in bodies)
