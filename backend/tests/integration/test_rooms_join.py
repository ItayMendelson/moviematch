"""Joining a Room (`movie-night-rooms` 3.2, Requirement 2; D-87).

Real endpoints, real rows and real cookies. Rooms that need a state or many Participants are
prepared with the helpers of `room_support`; everything the tests check goes through the API.
"""

import hashlib
import sqlite3
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI

from app.core.auth import RegisteredUser, get_actor
from app.core.config import Settings
from app.main import create_app
from app.services.room_service import GUEST_NOTICE
from tests.accounts_support import cookie_attributes
from tests.conftest import START, FixedClock
from tests.room_support import (
    add_guest,
    add_outsider,
    add_registered,
    add_room,
    client_for,
    create_room,
    error,
    fill_room,
    guest_cookie_value,
    install_routes,
    join,
    join_as,
    participant_rows,
    room_id_of,
    room_row,
    set_state,
)

HOUR = timedelta(hours=1)
NOT_FOUND = {"error": {"code": "ROOM_NOT_FOUND", "message": "Room not found."}}
ALL_STATES = ["collecting", "voting", "awaiting_host_choice", "closed"]


@pytest.fixture
def code(app: FastAPI) -> str:
    """A `collecting` Room created through the API by the Host Dana."""
    response = create_room(client_for(app, add_outsider(app, "dana@example.com", "Dana")))
    code: str = response.json()["code"]
    return code


def names(app: FastAPI, code: str) -> list[str]:
    return sorted(row.display_name for row in participant_rows(app, room_id_of(app, code)))


def room_state(app: FastAPI, code: str) -> tuple[int, object, str]:
    return room_row(app, room_id_of(app, code))


# --- 2.1 and 2.2: who is added ---


@pytest.mark.parametrize(
    "body",
    [
        None,
        {},
        {"display_name": "Ignored"},
        {"display_name": ""},
        {"display_name": 12},
        {"display_name": "x" * 100},
        {"display_name": "\ud800"},  # a lone surrogate
        {"display_name": "\u0000abc"},
    ],
)
def test_req_2_1_a_registered_user_joins_with_the_account_name_and_any_given_name_is_ignored(
    app: FastAPI, code: str, body: dict[str, object] | None
) -> None:
    """movie-night-rooms 2.1"""
    client = client_for(app, add_outsider(app, "omer@example.com", "Omer"))

    response = join(client, code, body)

    assert response.status_code == 201
    assert response.json() == {
        "code": code,
        "participant_id": response.json()["participant_id"],
        "display_name": "Omer",
        "is_host": False,
        "is_guest": False,
        "guest_notice": None,
    }
    assert names(app, code) == ["Dana", "Omer"]
    assert not any(name.startswith("mm_guest_") for name in response.cookies)
    omer = next(row for row in participant_rows(app, room_id_of(app, code)) if not row.is_host)
    assert omer.user_id is not None
    assert omer.guest_token_hash is None


def test_req_2_1_a_new_join_is_activity_and_a_rejected_join_is_not(
    app: FastAPI, code: str, clock: FixedClock
) -> None:
    """movie-night-rooms 2.1 (5.2): a new join raises `version` and `last_activity_at`."""
    assert room_state(app, code) == (1, START, "collecting")
    clock.advance(HOUR)

    assert join_as(client_for(app), code, "Gal").status_code == 201

    assert room_state(app, code) == (2, START + HOUR, "collecting")
    clock.advance(HOUR)
    assert error(join_as(client_for(app), code, "GAL")) == (409, "NAME_TAKEN")
    assert room_state(app, code) == (2, START + HOUR, "collecting")


def test_req_2_2_a_visitor_with_a_name_joins_as_a_guest_and_gets_a_guest_token_cookie(
    app: FastAPI, code: str, database_path: Path
) -> None:
    """movie-night-rooms 2.2"""
    install_routes(app, database_path)
    guest = client_for(app)

    response = join_as(guest, f" {code.lower()} ".strip(), "  Gal  ")

    assert response.status_code == 201
    body = response.json()
    assert (body["display_name"], body["is_guest"], body["is_host"]) == ("Gal", True, False)
    token = guest_cookie_value(response, code)  # the cookie name uses the normalized code
    assert token
    attributes = cookie_attributes(response.headers["set-cookie"])
    assert set(attributes) == {"httponly", "samesite", "path", "max-age"}
    assert attributes["samesite"] == "SameSite=lax"
    assert attributes["path"] == "Path=/api"
    assert attributes["max-age"] == f"Max-Age={30 * 24 * 60 * 60}"
    # The token is only in the cookie: not in the body, and the database holds only its hash.
    assert token not in response.text
    (row,) = [r for r in participant_rows(app, room_id_of(app, code)) if r.display_name == "Gal"]
    assert row.user_id is None
    assert row.guest_token_hash == hashlib.sha256(token.encode()).hexdigest()
    assert token not in database_dump(database_path)
    # The cookie opens this Room as this Participant.
    read = guest.get(f"/api/test/rooms/{code}")
    assert read.status_code == 200
    assert read.json()["participant_id"] == body["participant_id"]


def test_req_2_2_the_guest_cookie_is_secure_when_configured(
    settings: Settings, clock: FixedClock, code: str
) -> None:
    """movie-night-rooms 2.2 (COOKIE_SECURE, D-64)"""
    secure_app = create_app(replace(settings, cookie_secure=True), clock=clock)
    try:
        secure_code = create_room(
            client_for(secure_app, add_outsider(secure_app, "omer@example.com"))
        ).json()["code"]

        response = join_as(client_for(secure_app), secure_code, "Gal")

        attributes = cookie_attributes(response.headers["set-cookie"])
        assert "secure" in attributes
        assert "httponly" in attributes
    finally:
        secure_app.state.engine.dispose()


def test_req_2_3_a_guest_is_told_that_participation_is_temporary(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.3"""
    body = join_as(client_for(app), code, "Gal").json()

    assert body["guest_notice"] == GUEST_NOTICE
    assert "temporary" in body["guest_notice"]
    assert "deleted with this Room" in body["guest_notice"]


# --- 2.4 and 2.11: the existing participation ---


@pytest.mark.parametrize("state", ALL_STATES)
def test_req_2_4_a_registered_participant_who_joins_again_gets_the_same_participation(
    app: FastAPI, code: str, clock: FixedClock, state: str
) -> None:
    """movie-night-rooms 2.4: every Room state, and no second Participant."""
    client = client_for(app, add_outsider(app, "omer@example.com", "Omer"))
    first = join(client, code)
    assert first.status_code == 201
    set_state(app, room_id_of(app, code), state)
    before = room_state(app, code)
    clock.advance(HOUR)

    again = join(client, code)

    assert again.status_code == 200
    assert again.json() == first.json()
    assert names(app, code) == ["Dana", "Omer"]
    assert room_state(app, code) == before  # a repeated join is not Activity


@pytest.mark.parametrize("state", ["collecting", "voting", "closed"])
def test_req_2_4_an_existing_participation_is_answered_before_the_full_and_state_checks(
    app: FastAPI, code: str, state: str
) -> None:
    """movie-night-rooms 2.4: a full Room and a Room in `voting` still return the participation."""
    client = client_for(app, add_outsider(app, "omer@example.com", "Omer"))
    assert join(client, code).status_code == 201
    room_id = room_id_of(app, code)
    fill_room(app, room_id, code, 8)
    set_state(app, room_id, state)

    assert join(client, code).status_code == 200
    assert len(participant_rows(app, room_id)) == 8


@pytest.mark.parametrize("state", ALL_STATES)
def test_req_2_11_a_guest_with_a_valid_token_who_joins_again_gets_the_same_participation(
    app: FastAPI, code: str, clock: FixedClock, state: str
) -> None:
    """movie-night-rooms 2.11: every Room state, no name needed, no new token, no new row."""
    guest = client_for(app)
    first = join_as(guest, code, "Gal")
    assert first.status_code == 201
    set_state(app, room_id_of(app, code), state)
    before = room_state(app, code)
    clock.advance(HOUR)

    again = join(guest, code)  # no body: the token says who this is

    assert again.status_code == 200
    assert "set-cookie" not in again.headers
    assert again.json() == first.json()  # the notice is shown again (D-87)
    assert names(app, code) == ["Dana", "Gal"]
    assert room_state(app, code) == before


def test_req_2_11_a_given_name_is_ignored_and_a_full_or_voting_room_still_answers(
    app: FastAPI, code: str
) -> None:
    """movie-night-rooms 2.11: the existing participation comes before 2.6 and 2.7."""
    guest = client_for(app)
    first = join_as(guest, code, "Gal")
    room_id = room_id_of(app, code)
    fill_room(app, room_id, code, 8)
    set_state(app, room_id, "voting")

    again = join_as(guest, code, "Someone Else")

    assert again.status_code == 200
    assert again.json()["display_name"] == "Gal"
    assert again.json()["participant_id"] == first.json()["participant_id"]
    assert len(participant_rows(app, room_id)) == 8


def test_a_person_with_a_session_and_a_guest_token_is_a_registered_user_and_gets_a_second_seat(
    app: FastAPI, code: str
) -> None:
    """D-87, a known limitation: the Session wins (`security-privacy.md`), so a joined Guest who
    signs in and joins again is a new Registered Participant. The Guest seat stays until the Room
    expires, and nothing merges the two."""
    browser = client_for(app)
    assert join_as(browser, code, "Gal").status_code == 201
    browser.cookies.set("mm_session", add_outsider(app, "omer@example.com", "Omer")["mm_session"])

    again = join(browser, code)

    assert again.status_code == 201
    assert again.json()["is_guest"] is False
    assert names(app, code) == ["Dana", "Gal", "Omer"]


# --- 2.5 and 2.12: the code ---


def test_req_2_5_malformed_unknown_and_expired_codes_get_one_identical_answer(
    app: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 2.5: same status and body, for a Guest with a name and for a user."""
    add_room(app, "ABCDEF", last_activity_at=START - timedelta(hours=24))  # expired
    codes = ["ABC", "ABCDEFG", "!!!!!!", "ÄÄÄÄÄÄ", "ABCDE%20", "ZZZZZZ", "ABCDEF"]
    answers = []
    for index, target in enumerate(codes):
        # A different Client address for each request, so the join rate limit (2.9) stays out
        # of the way of this test.
        user = client_for(
            app,
            add_outsider(app, f"omer{index}@example.com"),
            address=f"198.51.100.{index}",
        )
        guest = client_for(app, address=f"198.51.100.{100 + index}")
        answers.append((join_as(guest, target, "Gal"), join(user, target)))
    # malformed x5, unknown, expired
    for guest_answer, user_answer in answers:
        assert guest_answer.status_code == user_answer.status_code == 404
        assert guest_answer.json() == user_answer.json() == NOT_FOUND


def test_req_2_12_codes_match_in_any_case_with_spaces_around_them(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.12"""
    for index, variant in enumerate([code.lower(), f"%20{code}%20", f"%20%20{code.lower()}"]):
        response = join_as(client_for(app), variant, f"Guest {index}")

        assert response.status_code == 201
        assert response.json()["code"] == code
    assert len(names(app, code)) == 4


# --- 2.6 and 2.7: capacity and state ---


@pytest.mark.parametrize("actor", ["guest", "registered"])
def test_req_2_6_a_full_room_rejects_the_next_join_and_adds_nobody(
    app: FastAPI, code: str, actor: str
) -> None:
    """movie-night-rooms 2.6 (BR-13)"""
    room_id = room_id_of(app, code)
    fill_room(app, room_id, code, 8)
    before = room_state(app, code)

    if actor == "guest":
        response = join_as(client_for(app), code, "Gal")
    else:
        response = join(client_for(app, add_outsider(app, "omer@example.com")), code)

    assert error(response) == (409, "ROOM_FULL")
    assert len(participant_rows(app, room_id)) == 8
    assert room_state(app, code) == before
    # the capacity check comes before the name check
    assert error(join_as(client_for(app), code, "Dana")) == (409, "ROOM_FULL")


def test_req_2_6_the_eighth_participant_is_accepted(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.6, 2.2: a Room with seven Participants still has room for one."""
    room_id = room_id_of(app, code)
    fill_room(app, room_id, code, 7)

    assert join_as(client_for(app), code, "Last Guest").status_code == 201
    assert len(participant_rows(app, room_id)) == 8


@pytest.mark.parametrize("state", ["voting", "awaiting_host_choice"])
@pytest.mark.parametrize("full", [False, True])
def test_req_2_7_a_room_that_is_voting_does_not_accept_new_participants(
    app: FastAPI, code: str, state: str, full: bool
) -> None:
    """movie-night-rooms 2.7: this code also wins over ROOM_FULL (design 3.3)."""
    room_id = room_id_of(app, code)
    if full:
        fill_room(app, room_id, code, 8)
    set_state(app, room_id, state)
    before = room_state(app, code)

    guest = join_as(client_for(app), code, "Gal")
    user = join(client_for(app, add_outsider(app, "omer@example.com")), code)

    assert error(guest) == (409, "ROOM_NOT_ACCEPTING_PARTICIPANTS")
    assert error(user) == (409, "ROOM_NOT_ACCEPTING_PARTICIPANTS")
    assert len(participant_rows(app, room_id)) == (8 if full else 1)
    assert room_state(app, code) == before


@pytest.mark.parametrize("full", [False, True])
def test_req_5_3_joining_a_closed_room_is_rejected_with_room_closed(
    app: FastAPI, code: str, full: bool
) -> None:
    """movie-night-rooms 5.3: `ROOM_CLOSED` wins over every other state code."""
    room_id = room_id_of(app, code)
    if full:
        fill_room(app, room_id, code, 8)
    set_state(app, room_id, "closed")

    assert error(join_as(client_for(app), code, "Gal")) == (409, "ROOM_CLOSED")
    assert error(join(client_for(app, add_outsider(app, "omer@example.com")), code)) == (
        409,
        "ROOM_CLOSED",
    )
    assert len(participant_rows(app, room_id)) == (8 if full else 1)


# --- 2.8: the Guest's name ---


@pytest.mark.parametrize(
    "name",
    [
        "",
        "   ",
        "x" * 41,
        " " + "x" * 41,
        None,
        12,
        ["Gal"],
        {"name": "Gal"},
        "\n\t ",
        "Gal\nZed",  # a newline inside the name
        "Gal\x00Zed",
        "\u0000abc",
        "\ud800",  # a lone surrogate
        "Gal\x1b[31m",
    ],
)
def test_req_2_8_an_invalid_guest_name_is_rejected_before_the_room_lookup(
    app: FastAPI, code: str, name: object
) -> None:
    """movie-night-rooms 2.8: 400 INVALID_INPUT, also for a code that does not exist."""
    before = room_state(app, code)

    for target in (code, "ZZZZZZ", "not a code"):
        response = join_as(client_for(app), target, name)
        assert error(response) == (400, "INVALID_INPUT")
        assert "Gal" not in response.text  # the message never repeats the value
    assert names(app, code) == ["Dana"]
    assert room_state(app, code) == before


@pytest.mark.parametrize("body", [None, {}, {"display_name": None}])
def test_req_2_8_a_missing_guest_name_is_rejected(
    app: FastAPI, code: str, body: dict[str, object] | None
) -> None:
    """movie-night-rooms 2.8"""
    assert error(join(client_for(app), code, body)) == (400, "INVALID_INPUT")
    assert names(app, code) == ["Dana"]


def test_req_2_8_names_of_one_to_forty_characters_are_accepted_and_trimmed(
    app: FastAPI, code: str
) -> None:
    """movie-night-rooms 2.8 (D-65): trimmed first, then 1 to 40 characters."""
    for name in ["G", "x" * 40, "  " + "y" * 40 + "  ", "  Gal  "]:
        assert join_as(client_for(app), code, name).status_code == 201

    assert names(app, code) == sorted(["Dana", "G", "x" * 40, "y" * 40, "Gal"])


def test_req_2_8_an_unknown_field_in_the_join_body_is_rejected(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.8 (`security-privacy.md`: reject unknown fields)"""
    response = join(client_for(app), code, {"display_name": "Gal", "is_host": True})

    assert error(response) == (400, "INVALID_INPUT")
    assert names(app, code) == ["Dana"]


def test_req_2_8_a_guest_of_another_room_without_a_name_gets_400_and_cannot_probe_codes(
    app: FastAPI, code: str
) -> None:
    """movie-night-rooms 2.8 (D-87): a missing name is a request-shape error (D-35 step 1). The
    answer is 400 for an existing Room, an unknown code and a Room the token does not open."""
    other_id = add_room(app, "AAAAAA")
    member = add_guest(app, other_id, "AAAAAA")
    visitor = client_for(app, member.cookies)

    for target in (code, "ZZZZZZ", "bad"):
        assert error(join(visitor, target)) == (400, "INVALID_INPUT")
        assert error(join_as(visitor, target, "")) == (400, "INVALID_INPUT")
    assert names(app, code) == ["Dana"]

    # With a valid name the same Guest joins the second Room and keeps the first cookie.
    assert join_as(visitor, code, "Gal").status_code == 201
    assert join(visitor, "AAAAAA").status_code == 200
    assert join(visitor, code).status_code == 200


# --- 2.13: names in the Room ---


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("Dana", "Dana"),
        ("Gal", "gal"),
        ("Gal", " GAL "),
        ("Straße", "STRASSE"),  # casefold, not lower()
        ("Jose\u0301", "Jos\u00e9"),  # decomposed and composed: the same visible name
        ("Jos\u00e9", "JOSE\u0301"),
    ],
)
def test_req_2_13_a_guest_name_equal_to_another_name_ignoring_case_is_taken(
    app: FastAPI, code: str, first: str, second: str
) -> None:
    """movie-night-rooms 2.13 (D-87): NFC, then casefold. The host is named Dana."""
    if first != "Dana":
        assert join_as(client_for(app), code, first).status_code == 201
    before = room_state(app, code)

    response = join_as(client_for(app), code, second)

    assert error(response) == (409, "NAME_TAKEN")
    assert room_state(app, code) == before
    assert len(names(app, code)) == (1 if first == "Dana" else 2)


def test_req_2_13_the_name_is_stored_as_the_guest_typed_it(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.13: only the comparison is normalized."""
    assert join_as(client_for(app), code, "  Jose\u0301 ").status_code == 201

    assert "Jose\u0301" in names(app, code)


def test_req_2_13_only_a_guest_name_can_be_taken(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.13: a Registered User takes the account name, even if a Guest has it."""
    assert join_as(client_for(app), code, "Omer").status_code == 201
    user = client_for(app, add_outsider(app, "omer@example.com", "omer"))

    response = join(user, code)

    assert response.status_code == 201
    assert names(app, code) == ["Dana", "Omer", "omer"]
    assert error(join_as(client_for(app), code, "Dana")) == (409, "NAME_TAKEN")  # the Host's name


def test_a_guest_name_with_markup_is_stored_and_returned_as_data(app: FastAPI, code: str) -> None:
    """Not a criterion: the API returns names as JSON text. Plain-text rendering (2.10) is a
    frontend test in task 3.3."""
    name = "<script>alert(1)</script>"

    response = join_as(client_for(app), code, name)

    assert response.status_code == 201
    assert response.json()["display_name"] == name
    assert response.headers["content-type"] == "application/json"


def test_a_user_deleted_after_the_session_was_read_gets_401_not_500(
    app: FastAPI, code: str
) -> None:
    """D-87: the Actor names a user whose row is already gone."""
    app.dependency_overrides[get_actor] = lambda: RegisteredUser(user_id=99999, session_id=1)

    response = join(client_for(app), code)

    assert error(response) == (401, "NOT_SIGNED_IN")
    assert names(app, code) == ["Dana"]


def test_a_repeated_join_of_a_registered_host_returns_the_host_participation(
    app: FastAPI, clock: FixedClock
) -> None:
    """movie-night-rooms 2.4: the Host is a Participant like any other."""
    room_id = add_room(app, "AAAAAA")
    host = add_registered(app, room_id, "dana@example.com", host=True)

    response = join(client_for(app, host.cookies), "AAAAAA")

    assert response.status_code == 200
    assert response.json()["participant_id"] == host.participant_id
    assert response.json()["is_host"] is True


def database_dump(path: Path) -> str:
    """Every value of every table as text, to show that a token is not stored anywhere."""
    connection = sqlite3.connect(path)
    try:
        tables = [
            r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
        ]
        return "\n".join(
            repr(row)
            for table in tables
            for row in connection.execute(f'SELECT * FROM "{table}"')  # noqa: S608
        )
    finally:
        connection.close()


def test_the_join_body_is_documented_as_an_optional_string(app: FastAPI) -> None:
    """Not a criterion (D-87): the schema says string or null although the field is typed `Any`,
    so that a Registered User's invalid name can be ignored instead of rejected."""
    field = app.openapi()["components"]["schemas"]["JoinIn"]["properties"]["display_name"]

    assert field["anyOf"] == [{"type": "string"}, {"type": "null"}]
