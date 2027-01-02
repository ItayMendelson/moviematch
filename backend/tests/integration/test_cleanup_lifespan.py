"""The cleanup loop in the app's lifespan (`movie-night-rooms` 5.1, D-59, D-68)."""

from datetime import timedelta

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.services.cleanup import CleanupLoop, CleanupStep
from tests.conftest import START, FixedClock, fast_password_hashing
from tests.expiry_support import add_full_room, room_exists, rows_of_room


def test_req_5_1_the_app_deletes_expired_rooms_when_it_starts(
    database_url: str, clock: FixedClock
) -> None:
    """movie-night-rooms 5.1: the first cleanup run happens at startup."""
    settings = Settings(database_url=database_url, frontend_origin="http://x.example.com")
    app = create_app(settings, clock=clock, password_hashing=fast_password_hashing())
    room = add_full_room(app, "K7Q2PM", "host@example.com", last_activity_at=START)
    clock.advance(timedelta(hours=24))
    with TestClient(app):
        # The default loop runs at once; wait until its first run is over.
        assert app.state.cleanup_loop.wait_first_run(5)
    assert all(count == 0 for count in rows_of_room(app, room).values())
    assert not room_exists(app, room.room_id)


def test_shutdown_stops_the_loop_before_the_engine_is_disposed(
    database_url: str, clock: FixedClock
) -> None:
    settings = Settings(database_url=database_url, frontend_origin="http://x.example.com")
    loop = CleanupLoop([CleanupStep("noop", lambda: {})], interval_seconds=3600)
    app = create_app(
        settings, clock=clock, password_hashing=fast_password_hashing(), cleanup_loop=loop
    )
    seen: list[bool] = []
    engine = app.state.engine
    original_dispose = engine.dispose

    def dispose(*args: object, **kwargs: object) -> None:
        seen.append(loop.is_running)
        original_dispose(*args, **kwargs)

    engine.dispose = dispose  # type: ignore[method-assign]
    with TestClient(app):
        assert loop.wait_first_run(5)
        assert loop.is_running
    assert seen == [False]  # stopped before dispose, and dispose ran once


def test_tests_without_the_lifespan_start_no_thread(database_url: str, clock: FixedClock) -> None:
    """Plain TestClient requests do not run the lifespan, so most tests start no thread."""
    settings = Settings(database_url=database_url, frontend_origin="http://x.example.com")
    app = create_app(settings, clock=clock, password_hashing=fast_password_hashing())
    TestClient(app).get("/api/does-not-exist")
    assert not app.state.cleanup_loop.is_running
    app.state.engine.dispose()
