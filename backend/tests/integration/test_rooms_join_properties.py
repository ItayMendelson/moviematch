"""Properties of creating and joining (`movie-night-rooms` design, Correctness Properties 3 to 5).

Hypothesis drives the real endpoints against one migrated database file. The properties only
need create and join, so account deletion and voting are not part of the sequences (Property 4
also covers them in later tasks). The join limiter has a very high limit here.
"""

from collections.abc import Iterator
from itertools import count
from pathlib import Path
from urllib.parse import quote

import pytest
from alembic import command
from fastapi import FastAPI
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from hypothesis.stateful import (
    Bundle,
    RuleBasedStateMachine,
    invariant,
    multiple,
    rule,
    run_state_machine_as_test,
)
from sqlalchemy import func, select

from app.core.config import Settings
from app.core.rate_limit import SlidingWindowLimiter
from app.main import create_app
from app.models import Participant, Room
from tests.conftest import FRONTEND_ORIGIN, START, FixedClock, alembic_config
from tests.room_support import (
    add_outsider,
    client_for,
    create_room,
    error,
    join,
    join_as,
    participant_rows,
    room_id_of,
    set_state,
)

STATES = ["collecting", "voting", "awaiting_host_choice", "closed"]
NOT_FOUND = {"error": {"code": "ROOM_NOT_FOUND", "message": "Room not found."}}
REJECTIONS = {"ROOM_CLOSED", "ROOM_NOT_ACCEPTING_PARTICIPANTS", "ROOM_FULL", "NAME_TAKEN"}
NAMES = ["Gal", "gal", "Dana", "Omer", "Noa", "Jose\u0301", "Jos\u00e9", "Straße", "STRASSE"]
unique = count()


@pytest.fixture(scope="module")
def prop_app(tmp_path_factory: pytest.TempPathFactory) -> Iterator[FastAPI]:
    path: Path = tmp_path_factory.mktemp("properties") / "properties.db"
    url = f"sqlite:///{path.as_posix()}"
    command.upgrade(alembic_config(url), "head")
    app = create_app(
        Settings(database_url=url, frontend_origin=FRONTEND_ORIGIN),
        clock=FixedClock(START),
        join_rate_limiter=SlidingWindowLimiter(10**9, 60),
    )
    yield app
    app.state.engine.dispose()


def new_host_room(app: FastAPI) -> str:
    host = add_outsider(app, f"host{next(unique)}@example.com", "Host")
    code: str = create_room(client_for(app, host)).json()["code"]
    return code


@settings(
    max_examples=60,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(
    steps=st.lists(
        st.sampled_from(
            ["join_user", "join_guest", *(f"state:{s}" for s in STATES)],
        ),
        max_size=14,
    )
)
def test_req_2_4_and_2_11_property_5_repeated_joins_never_add_a_second_participant(
    prop_app: FastAPI, steps: list[str]
) -> None:
    """movie-night-rooms 2.4, 2.11 (Property 5): whatever the Room state, a person who has
    joined gets the same participation again, and a person who has not is judged by the state."""
    code = new_host_room(prop_app)
    room_id = room_id_of(prop_app, code)
    user = client_for(prop_app, add_outsider(prop_app, f"user{next(unique)}@example.com", "Omer"))
    guest = client_for(prop_app)
    state = "collecting"
    seats: dict[str, int] = {}
    state_error = {"voting": "ROOM_NOT_ACCEPTING_PARTICIPANTS", "closed": "ROOM_CLOSED"}

    for step in steps:
        if step.startswith("state:"):
            state = step.removeprefix("state:")
            set_state(prop_app, room_id, state)
            continue
        response = join(user, code) if step == "join_user" else join_as(guest, code, "Gal")
        if step in seats:
            assert response.status_code == 200
            assert response.json()["participant_id"] == seats[step]
        elif state == "collecting":
            assert response.status_code == 201
            seats[step] = response.json()["participant_id"]
        else:
            expected = state_error.get(state, "ROOM_NOT_ACCEPTING_PARTICIPANTS")
            assert error(response) == (409, expected)

    assert len(participant_rows(prop_app, room_id)) == 1 + len(seats)


@settings(
    max_examples=60,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(
    flips=st.lists(st.booleans(), min_size=6, max_size=6),
    left=st.integers(0, 3),
    right=st.integers(0, 3),
)
def test_req_2_12_property_3_a_code_matches_in_any_case_with_spaces_around_it(
    prop_app: FastAPI, flips: list[bool], left: int, right: int
) -> None:
    """movie-night-rooms 2.12 (Property 3): any change of letter case and surrounding spaces
    finds the same Room."""
    code = new_host_room(prop_app)
    cased = "".join(ch.lower() if flip else ch for ch, flip in zip(code, flips, strict=True))
    variant = "%20" * left + cased + "%20" * right

    response = join_as(client_for(prop_app), variant, f"Guest {next(unique)}")

    assert response.status_code == 201
    assert response.json()["code"] == code


@settings(
    max_examples=80,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(raw=st.text(min_size=1, max_size=12).filter(lambda t: "/" not in t and t not in (".", "..")))
def test_req_2_5_property_3_any_code_that_is_not_a_live_room_gets_one_identical_answer(
    prop_app: FastAPI, raw: str
) -> None:
    """movie-night-rooms 2.5 (Property 3): malformed or unknown, the status and body are the same.
    A text with "/" is left out: it is a different URL path, so no Room Code can contain it.
    "." and ".." are left out too: the HTTP client removes them from the URL before sending."""
    from app.services.room_codes import match_room_code

    if match_room_code(raw) is not None:
        return  # a well-formed code that might exist: not what this property is about
    response = join_as(client_for(prop_app), quote(raw, safe=""), "Gal")

    assert response.status_code == 404
    assert response.json() == NOT_FOUND


class RoomMachine(RuleBasedStateMachine):
    """Random sequences of create, join, re-join and state changes (Property 4)."""

    users = Bundle("users")
    rooms = Bundle("rooms")
    guests = Bundle("guests")

    def __init__(self, app: FastAPI) -> None:
        super().__init__()
        self.app = app
        self.seats: dict[tuple[str, str], int] = {}

    @rule(target=users)
    def new_user(self) -> dict[str, str]:
        return add_outsider(self.app, f"machine{next(unique)}@example.com", "Omer")

    @rule(target=rooms, user=users)
    def create(self, user: dict[str, str]) -> str:
        response = create_room(client_for(self.app, user))
        assert response.status_code == 201
        code: str = response.json()["code"]
        self.seats[(user["mm_session"], code)] = response.json()["participant_id"]
        return code

    @rule(user=users, code=rooms)
    def join_as_user(self, user: dict[str, str], code: str) -> None:
        response = join(client_for(self.app, user), code)
        key = (user["mm_session"], code)
        if key in self.seats:
            assert response.status_code == 200
            assert response.json()["participant_id"] == self.seats[key]
        elif response.status_code == 201:
            self.seats[key] = response.json()["participant_id"]
        else:
            assert error(response)[1] in REJECTIONS - {"NAME_TAKEN"}

    @rule(target=guests, code=rooms, name=st.sampled_from(NAMES))
    def join_as_new_guest(self, code: str, name: str) -> object:
        client = client_for(self.app)
        response = join_as(client, code, name)
        if response.status_code == 201:
            return multiple((client, code, response.json()["participant_id"]))
        assert error(response)[1] in REJECTIONS
        return multiple()

    @rule(guest=guests)
    def guest_joins_again(self, guest: tuple[object, str, int]) -> None:
        client, code, participant_id = guest
        response = join(client, code)  # type: ignore[arg-type]
        assert response.status_code == 200
        assert response.json()["participant_id"] == participant_id

    @rule(code=rooms, state=st.sampled_from(STATES))
    def change_state(self, code: str, state: str) -> None:
        set_state(self.app, room_id_of(self.app, code), state)

    @invariant()
    def every_room_has_one_host_and_at_most_eight_participants(self) -> None:
        with self.app.state.session_factory() as db:
            rooms = db.scalar(select(func.count()).select_from(Room)) or 0
            hosts = dict(
                db.execute(
                    select(Participant.room_id, func.count())
                    .where(Participant.is_host.is_(True))
                    .group_by(Participant.room_id)
                ).all()
            )
            sizes = dict(
                db.execute(
                    select(Participant.room_id, func.count()).group_by(Participant.room_id)
                ).all()
            )
        assert len(hosts) == rooms
        assert set(hosts.values()) <= {1}
        assert all(size <= 8 for size in sizes.values())


def test_property_4_every_room_keeps_exactly_one_host_through_any_sequence(
    prop_app: FastAPI,
) -> None:
    """movie-night-rooms 1.3 (Property 4): create, join, re-join and state changes in any order."""
    run_state_machine_as_test(
        lambda: RoomMachine(prop_app),
        settings=settings(max_examples=25, stateful_step_count=30, deadline=None, print_blob=True),
    )
