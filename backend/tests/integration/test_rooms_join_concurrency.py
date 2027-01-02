"""Parallel joins with real threads (`movie-night-rooms` 2.4, 2.6, 2.13; Property 6).

One write transaction (`BEGIN IMMEDIATE`) covers the checks and the insert, so parallel joins
cannot exceed [8] Participants, take the same name or add a person twice. The app here has a join
limiter with a very high limit: every rejected join (ROOM_FULL, NAME_TAKEN) counts as a failure,
and the default limit of 11 would turn part of these requests into 429 and hide the result.
"""

import threading
from collections import Counter
from collections.abc import Callable, Iterator

import pytest
from fastapi import FastAPI

from app.core.config import Settings
from app.core.rate_limit import SlidingWindowLimiter
from app.main import create_app
from tests.conftest import FixedClock
from tests.room_support import (
    add_outsider,
    client_for,
    create_room,
    join,
    join_as,
    participant_rows,
    room_id_of,
)

ROUNDS = 3


@pytest.fixture
def open_app(settings: Settings, clock: FixedClock) -> Iterator[FastAPI]:
    app = create_app(settings, clock=clock, join_rate_limiter=SlidingWindowLimiter(100_000, 60))
    yield app
    app.state.engine.dispose()


def new_room(app: FastAPI, email: str = "dana@example.com") -> str:
    code: str = create_room(client_for(app, add_outsider(app, email, "Dana"))).json()["code"]
    return code


def run_in_parallel(
    calls: list[Callable[[], tuple[int, str | None]]],
) -> list[tuple[int, str | None]]:
    """Start every call at the same moment, each on its own thread."""
    barrier = threading.Barrier(len(calls))
    results: list[tuple[int, str | None]] = [(0, None)] * len(calls)
    failures: list[BaseException] = []

    def worker(index: int) -> None:
        try:
            barrier.wait()
            results[index] = calls[index]()
        except BaseException as exc:  # reported in the main thread
            failures.append(exc)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(len(calls))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert not failures, failures
    return results


def outcome(response: object) -> tuple[int, str | None]:
    status: int = response.status_code  # type: ignore[attr-defined]
    body = response.json()  # type: ignore[attr-defined]
    return status, body.get("error", {}).get("code")


def test_req_2_6_parallel_joins_never_exceed_eight_participants(open_app: FastAPI) -> None:
    """movie-night-rooms 2.6 (Property 6, BR-13): 16 Guests join a Room with a Host at once."""
    for round_number in range(ROUNDS):
        code = new_room(open_app, f"dana{round_number}@example.com")
        calls = [
            (
                lambda i=i, code=code: outcome(
                    join_as(client_for(open_app, address=f"198.51.100.{i}"), code, f"Guest {i}")
                )
            )
            for i in range(16)
        ]

        results = run_in_parallel(calls)

        assert Counter(results) == Counter({(201, None): 7, (409, "ROOM_FULL"): 9})
        assert len(participant_rows(open_app, room_id_of(open_app, code))) == 8


def test_req_2_6_parallel_registered_users_and_guests_share_the_eight_seats(
    open_app: FastAPI,
) -> None:
    """movie-night-rooms 2.6 (Property 6): both actor types compete for the same seats."""
    code = new_room(open_app)
    users = [add_outsider(open_app, f"user{i}@example.com", f"User {i}") for i in range(8)]
    calls = [
        (lambda c=c, i=i: outcome(join(client_for(open_app, c, address=f"198.51.100.{i}"), code)))
        for i, c in enumerate(users)
    ] + [
        (
            lambda i=i: outcome(
                join_as(client_for(open_app, address=f"198.51.101.{i}"), code, f"Guest {i}")
            )
        )
        for i in range(8)
    ]

    results = run_in_parallel(calls)

    assert Counter(results) == Counter({(201, None): 7, (409, "ROOM_FULL"): 9})
    rows = participant_rows(open_app, room_id_of(open_app, code))
    assert len(rows) == 8
    assert sum(1 for row in rows if row.is_host) == 1


def test_req_2_13_parallel_guests_with_the_same_name_get_one_seat(open_app: FastAPI) -> None:
    """movie-night-rooms 2.13: the name check and the insert cannot be separated by another join."""
    code = new_room(open_app)
    variants = ["Gal", "gal", " GAL ", "Gal", "gAl", "GAL"]
    calls = [
        (
            lambda n=n, i=i: outcome(
                join_as(client_for(open_app, address=f"198.51.100.{i}"), code, n)
            )
        )
        for i, n in enumerate(variants)
    ]

    results = run_in_parallel(calls)

    assert Counter(results) == Counter({(201, None): 1, (409, "NAME_TAKEN"): 5})
    assert len(participant_rows(open_app, room_id_of(open_app, code))) == 2


def test_req_2_4_parallel_joins_of_one_registered_user_add_one_participant(
    open_app: FastAPI,
) -> None:
    """movie-night-rooms 2.4 (Property 5): one account, eight simultaneous requests."""
    code = new_room(open_app)
    cookies = add_outsider(open_app, "omer@example.com", "Omer")
    calls = [
        (lambda i=i: outcome(join(client_for(open_app, cookies, address=f"198.51.100.{i}"), code)))
        for i in range(8)
    ]

    results = run_in_parallel(calls)

    assert Counter(results) == Counter({(201, None): 1, (200, None): 7})
    assert len(participant_rows(open_app, room_id_of(open_app, code))) == 2


def test_req_2_11_parallel_joins_with_one_guest_token_add_one_participant(
    open_app: FastAPI,
) -> None:
    """movie-night-rooms 2.11 (Property 5): one Guest token, eight simultaneous requests."""
    code = new_room(open_app)
    first = join_as(client_for(open_app), code, "Gal")
    cookies = {f"mm_guest_{code}": first.cookies[f"mm_guest_{code}"]}
    calls = [
        (lambda i=i: outcome(join(client_for(open_app, cookies, address=f"198.51.100.{i}"), code)))
        for i in range(8)
    ]

    results = run_in_parallel(calls)

    assert Counter(results) == Counter({(200, None): 8})
    assert len(participant_rows(open_app, room_id_of(open_app, code))) == 2
