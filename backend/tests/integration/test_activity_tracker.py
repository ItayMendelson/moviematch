"""ActivityTracker (`movie-night-rooms` task 2): `last_activity_at` and `version` (D-86)."""

from datetime import timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.db import write_transaction
from app.services.activity_tracker import ActivityTracker
from tests.conftest import START, FixedClock
from tests.room_support import add_registered, add_room, install_routes, room_row

CODE = "AAAAAA"


def test_a_change_raises_the_version_by_one_and_sets_the_clock_time(
    app: FastAPI, database_path: Path, clock: FixedClock
) -> None:
    install_routes(app, database_path)
    room_id = add_room(app, CODE)
    host = add_registered(app, room_id, "host@example.test", host=True)
    assert room_row(app, room_id)[:2] == (1, START)
    for expected in (2, 3):
        clock.advance(timedelta(minutes=1))
        response = TestClient(app, cookies=host.cookies).post(f"/api/test/rooms/{CODE}/change")
        assert response.status_code == 200
        assert room_row(app, room_id)[:2] == (expected, clock.now())


def test_the_room_object_of_the_session_shows_the_new_values(
    app: FastAPI, database_path: Path, clock: FixedClock
) -> None:
    """Endpoints return `version` from `access.room`, and the session keeps loaded objects
    after a commit, so the tracker must refresh the object it changed."""
    install_routes(app, database_path)
    room_id = add_room(app, CODE)
    host = add_registered(app, room_id, "host@example.test", host=True)
    clock.advance(timedelta(minutes=1))
    body = TestClient(app, cookies=host.cookies).post(f"/api/test/rooms/{CODE}/change").json()
    assert body["version"] == 2
    assert body["last_activity_at"] == clock.now().isoformat()
    assert body["same_object"] is True


def test_record_outside_a_write_transaction_is_refused(app: FastAPI) -> None:
    room_id = add_room(app, CODE)
    with app.state.session_factory() as db, pytest.raises(RuntimeError, match="write_transaction"):
        ActivityTracker(app.state.clock).record(db, room_id)


def test_record_for_a_missing_room_fails_and_changes_nothing(app: FastAPI) -> None:
    room_id = add_room(app, CODE)
    with (
        app.state.session_factory() as db,
        pytest.raises(LookupError),
        write_transaction(db),
    ):
        ActivityTracker(app.state.clock).record(db, room_id + 100)
    assert room_row(app, room_id)[:2] == (1, START)
