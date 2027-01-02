"""A Guest's name and token stay out of logs (`movie-night-rooms` 7.5, Property 14).

The app is built after logging is set to DEBUG for everything, including the SQLAlchemy engine,
because the engine decides at creation whether it logs statements. The test first checks that
logs were really captured, so that it cannot pass on empty output.
"""

import logging
from collections.abc import Iterator

import pytest
from fastapi import FastAPI

from app.core.config import Settings
from app.main import create_app
from tests.conftest import FixedClock
from tests.room_support import add_outsider, client_for, create_room, error, join, join_as

GUEST_NAME = "Zed-Quux-Marker"
OTHER_GUEST_NAME = "Yarrow-Plinth-Marker"


@pytest.fixture
def logged_app(
    settings: Settings, clock: FixedClock, caplog: pytest.LogCaptureFixture
) -> Iterator[FastAPI]:
    caplog.set_level(logging.DEBUG)
    caplog.set_level(logging.DEBUG, logger="sqlalchemy.engine")
    app = create_app(settings, clock=clock)
    yield app
    app.state.engine.dispose()


def test_req_7_5_no_guest_name_or_token_is_logged_and_only_a_hash_is_stored(
    logged_app: FastAPI, caplog: pytest.LogCaptureFixture, capfd: pytest.CaptureFixture[str]
) -> None:
    """movie-night-rooms 7.5: zero occurrences of the test Guest's name and token in the logs,
    for a new join, a repeated join, rejected joins and an unexpected server error."""
    code = create_room(client_for(logged_app, add_outsider(logged_app, "dana@example.com"))).json()[
        "code"
    ]
    guest = client_for(logged_app, address="198.51.100.1")
    first = join_as(guest, code, GUEST_NAME)
    token = first.cookies[f"mm_guest_{code}"]
    bodies = [first.text]

    bodies.append(join(guest, code).text)  # repeated join, the cookie carries the token
    bodies.append(join_as(client_for(logged_app, address="198.51.100.2"), code, GUEST_NAME).text)
    bodies.append(
        join_as(client_for(logged_app, address="198.51.100.3"), code, GUEST_NAME.lower()).text
    )
    bodies.append(
        join_as(client_for(logged_app, address="198.51.100.4"), code, GUEST_NAME + "\x00").text
    )
    bodies.append(
        join_as(client_for(logged_app, address="198.51.100.5"), "ZZZZZZ", GUEST_NAME).text
    )
    bodies.append(
        client_for(logged_app, address="198.51.100.6")
        .post(
            f"/api/rooms/{code}/participants",
            content=b'{"display_name": "' + GUEST_NAME.encode() + b'"',  # broken JSON
            headers={"Content-Type": "application/json"},
        )
        .text
    )

    def crash(*args: object, **kwargs: object) -> object:
        raise RuntimeError(f"synthetic failure for {OTHER_GUEST_NAME} with {token}")

    logged_app.state.room_service.join = crash
    crashed = join_as(client_for(logged_app, address="198.51.100.7"), code, OTHER_GUEST_NAME)
    assert error(crashed) == (500, "INTERNAL_ERROR")
    bodies.append(crashed.text)

    logs = caplog.text
    streams = capfd.readouterr()
    assert "INSERT INTO participants" in logs  # the logs were captured, with DEBUG statements
    assert "Unhandled RuntimeError" in logs
    for secret in (GUEST_NAME, GUEST_NAME.lower(), OTHER_GUEST_NAME, token):
        assert secret not in logs
        assert secret not in streams.out
        assert secret not in streams.err
    # The two answers that return the Guest's own participation show the name. Every error body
    # shows neither a name nor a token. No body shows the token.
    for body in bodies[2:]:
        assert GUEST_NAME.lower() not in body.lower()
        assert OTHER_GUEST_NAME not in body
    for body in bodies:
        assert token not in body
