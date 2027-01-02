"""The join rate limit (`movie-night-rooms` 2.9, design 3.3, D-35 step 0, D-87).

"More than [10] failed attempts within 1 minute": 11 failures are processed and the 12th attempt
gets 429. The limiter in the `app` fixture uses the settable clock `monotonic`.
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response

from tests.conftest import FakeMonotonic
from tests.room_support import (
    add_outsider,
    add_room,
    client_for,
    create_room,
    error,
    join,
    join_as,
    participant_rows,
    room_id_of,
)

BROKEN_JSON = b"{oops"
JSON = {"Content-Type": "application/json"}
TOO_MANY = (429, "TOO_MANY_ATTEMPTS")


@pytest.fixture
def code(app: FastAPI) -> str:
    """A `collecting` Room with the Host Dana."""
    response = create_room(client_for(app, add_outsider(app, "dana@example.com", "Dana")))
    code: str = response.json()["code"]
    return code


def fail_404(client: TestClient) -> int:
    return join_as(client, "ZZZZZZ", "Gal").status_code


def test_req_2_9_the_twelfth_attempt_is_blocked_after_eleven_failures(app: FastAPI) -> None:
    """movie-night-rooms 2.9: 11 failures are processed, the 12th gets 429."""
    client = client_for(app)

    assert [fail_404(client) for _ in range(11)] == [404] * 11

    assert error(join_as(client, "ZZZZZZ", "Gal")) == TOO_MANY
    assert error(join_as(client, "ZZZZZZ", "Gal")) == TOO_MANY


def test_req_2_9_the_block_also_stops_a_valid_join(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.9: the 429 comes before everything else, including a good request."""
    client = client_for(app)
    for _ in range(11):
        fail_404(client)

    assert error(join_as(client, code, "Gal")) == TOO_MANY
    assert [row.display_name for row in participant_rows(app, room_id_of(app, code))] == ["Dana"]


@pytest.mark.parametrize("kind", ["invalid name (400)", "unknown code (404)", "name taken (409)"])
def test_req_2_9_every_join_answered_with_400_or_more_counts_as_a_failure(
    app: FastAPI, code: str, kind: str
) -> None:
    """movie-night-rooms 2.9 (design 3.3: a failed attempt is any answer of 400 or higher)"""
    client = client_for(app)
    attempts = {
        "invalid name (400)": lambda: join_as(client, code, ""),
        "unknown code (404)": lambda: join_as(client, "ZZZZZZ", "Gal"),
        "name taken (409)": lambda: join_as(client, code, "Dana"),
    }
    expected = {"invalid name (400)": 400, "unknown code (404)": 404, "name taken (409)": 409}

    assert [attempts[kind]().status_code for _ in range(11)] == [expected[kind]] * 11

    assert attempts[kind]().status_code == 429


def test_req_2_9_successful_and_repeated_joins_do_not_count(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.9: a success removes its own entry from the count."""
    client = client_for(app, add_outsider(app, "omer@example.com", "Omer"))
    assert join(client, code).status_code == 201
    for _ in range(30):
        assert join(client, code).status_code == 200  # repeated joins
    for index in range(5):
        assert join_as(client_for(app), code, f"Guest {index}").status_code == 201

    assert [fail_404(client) for _ in range(11)] == [404] * 11
    assert fail_404(client) == 429


def test_req_2_9_a_429_does_not_extend_the_block_and_the_oldest_failure_ends_it(
    app: FastAPI, monotonic: FakeMonotonic
) -> None:
    """movie-night-rooms 2.9: the block ends 60 seconds after the oldest failure in the window.

    Five failures at t=0, six more at t=30. Blocked answers at t=31 and t=59 are not counted.
    At t=60 the five oldest have left the window, so the Client can try again, although its
    newest failure is only 30 seconds old.
    """
    client = client_for(app)
    start = monotonic.value
    for _ in range(5):
        assert fail_404(client) == 404
    monotonic.value = start + 30
    for _ in range(6):
        assert fail_404(client) == 404
    monotonic.value = start + 31
    assert fail_404(client) == 429
    monotonic.value = start + 59.5
    assert fail_404(client) == 429  # still blocked, and this 429 is not recorded

    monotonic.value = start + 60
    assert fail_404(client) == 404  # the oldest five are gone: this attempt is processed
    assert fail_404(client) == 404  # six old + this one = 7 failures, still below 11


def test_req_2_9_the_limit_is_per_client_address(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.9: another Client is not blocked."""
    blocked = client_for(app, address="198.51.100.1")
    other = client_for(app, address="198.51.100.2")
    for _ in range(11):
        fail_404(blocked)
    assert fail_404(blocked) == 429

    assert join_as(other, code, "Gal").status_code == 201


def test_req_2_9_the_client_is_the_connection_address_not_a_forwarded_header(
    app: FastAPI, code: str
) -> None:
    """movie-night-rooms 2.9 (D-38, D-63): uvicorn and nginx supply the real address, so the app
    never reads X-Forwarded-For itself. A client cannot dodge the limit by changing the header."""
    client = client_for(app, address="198.51.100.1")
    for index in range(11):
        response = join_as_with_header(client, "ZZZZZZ", f"192.0.2.{index}")
        assert response.status_code == 404

    blocked = join_as_with_header(client, code, "192.0.2.200")  # a fresh claimed address
    assert error(blocked) == TOO_MANY
    # the reverse: a blocked claimed address does not block another real address
    other = client_for(app, address="198.51.100.9")
    assert join_as_with_header(other, code, "192.0.2.0").status_code == 201


def join_as_with_header(client: TestClient, code: str, forwarded_for: str) -> Response:
    return client.post(
        f"/api/rooms/{code}/participants",
        json={"display_name": "Gal"},
        headers={"X-Forwarded-For": forwarded_for},
    )


def test_req_2_9_broken_json_counts_as_a_failure_and_the_429_still_comes_first(
    app: FastAPI, code: str
) -> None:
    """movie-night-rooms 2.9 (D-35 step 0, D-87): FastAPI rejects broken JSON before any
    dependency runs, and those 400 answers still count. The 12th request gets 429, not 400."""
    client = client_for(app)
    url = f"/api/rooms/{code}/participants"

    statuses = [client.post(url, content=BROKEN_JSON, headers=JSON) for _ in range(11)]

    assert [error(r) for r in statuses] == [(400, "INVALID_INPUT")] * 11
    assert error(client.post(url, content=BROKEN_JSON, headers=JSON)) == TOO_MANY
    assert error(join_as(client, code, "Gal")) == TOO_MANY  # a good request is blocked too


def test_req_2_9_failures_made_of_broken_json_and_of_unknown_fields_block_a_valid_join(
    app: FastAPI, code: str
) -> None:
    """movie-night-rooms 2.9: every kind of 400 counts, whether FastAPI or the service made it."""
    client = client_for(app)
    url = f"/api/rooms/{code}/participants"
    for _ in range(5):
        assert client.post(url, content=BROKEN_JSON, headers=JSON).status_code == 400
    for _ in range(6):
        assert join(client, code, {"display_name": "Gal", "extra": 1}).status_code == 400

    assert error(join_as(client, code, "Gal")) == TOO_MANY


def test_req_2_9_an_unexpected_server_error_is_not_counted(app: FastAPI, code: str) -> None:
    """movie-night-rooms 2.9 (D-87, as sign-in in D-65): a bug is not the Client's failure."""
    client = client_for(app)
    real_join = app.state.room_service.join

    def crash(*args: object, **kwargs: object) -> object:
        raise RuntimeError("synthetic failure")

    app.state.room_service.join = crash
    assert [error(join_as(client, code, "Gal")) for _ in range(15)] == [
        (500, "INTERNAL_ERROR")
    ] * 15
    app.state.room_service.join = real_join

    assert [fail_404(client) for _ in range(11)] == [404] * 11
    assert fail_404(client) == 429


def test_req_2_9_only_join_is_limited(app: FastAPI) -> None:
    """movie-night-rooms 2.9: creating a Room has no such limit."""
    client = client_for(app, add_outsider(app, "dana@example.com"))
    for _ in range(11):
        fail_404(client)

    assert create_room(client).status_code == 201


def test_a_blocked_client_still_reaches_other_endpoints(app: FastAPI) -> None:
    """Not a criterion: the limit belongs to the join endpoint only."""
    add_room(app, "AAAAAA")
    client = client_for(app)
    for _ in range(11):
        fail_404(client)

    assert client.get("/api/me").status_code == 401  # answered normally, not 429
