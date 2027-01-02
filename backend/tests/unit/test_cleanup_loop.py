"""The cleanup loop (`structure.md`, services/cleanup; D-36, D-59, D-68).

No test waits for the real interval: the interval is 0 (the loop runs again at once) or one
hour (stopping must interrupt the wait).
"""

import logging
import threading
import time

import pytest

from app.services.cleanup import CLEANUP_INTERVAL_SECONDS, CleanupLoop, CleanupStep

MARKER_ROOM_CODE = "K7Q2PM"


class Recorder:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.lock = threading.Lock()
        self.event = threading.Event()

    def step(self, name: str, *, fail: bool = False, counts: dict[str, int] | None = None):
        def run() -> dict[str, int]:
            with self.lock:
                self.calls.append(name)
            self.event.set()
            if fail:
                raise RuntimeError(f"room {MARKER_ROOM_CODE} token abc")  # must not reach the log
            return counts or {"deleted": 0}

        return CleanupStep(name, run)

    def wait_for(self, predicate, timeout: float = 5.0) -> bool:  # type: ignore[no-untyped-def]
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self.lock:
                if predicate(list(self.calls)):
                    return True
            time.sleep(0.005)
        return False


def test_the_interval_is_ten_minutes() -> None:
    """movie-night-rooms 5.1 (D-36): the loop runs every [10] minutes."""
    assert CLEANUP_INTERVAL_SECONDS == 600


def test_req_5_1_runs_once_at_startup_without_waiting_for_the_interval() -> None:
    """movie-night-rooms 5.1"""
    recorder = Recorder()
    loop = CleanupLoop([recorder.step("rooms"), recorder.step("catalog")], interval_seconds=3600)
    loop.start()
    try:
        assert recorder.wait_for(lambda calls: calls == ["rooms", "catalog"])
    finally:
        assert loop.stop()


def test_req_5_1_a_failing_step_stops_neither_the_other_step_nor_the_loop(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """movie-night-rooms 5.1: the Room step fails every time; the catalog step still runs, and
    the loop goes on to the next run."""
    caplog.set_level(logging.DEBUG)
    recorder = Recorder()
    loop = CleanupLoop(
        [recorder.step("rooms", fail=True), recorder.step("catalog")], interval_seconds=0
    )
    loop.start()
    try:
        assert recorder.wait_for(lambda calls: calls.count("catalog") >= 3)
    finally:
        assert loop.stop()
    assert "RuntimeError" in caplog.text
    assert MARKER_ROOM_CODE not in caplog.text
    assert "token" not in caplog.text


def test_stop_is_quick_and_does_not_wait_for_the_interval() -> None:
    recorder = Recorder()
    loop = CleanupLoop([recorder.step("rooms")], interval_seconds=3600)
    loop.start()
    assert recorder.event.wait(5)
    started = time.monotonic()
    assert loop.stop()
    assert time.monotonic() - started < 1.0
    assert not loop.is_running


def test_run_once_logs_only_counts(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    recorder = Recorder()
    loop = CleanupLoop(
        [
            recorder.step("rooms", counts={"deleted": 3}),
            recorder.step("catalog", counts={"lists": 2}),
        ],
        interval_seconds=3600,
    )
    loop.run_once()
    assert "rooms" in caplog.text and "deleted=3" in caplog.text
    assert "lists=2" in caplog.text


def test_run_once_reports_which_steps_failed() -> None:
    recorder = Recorder()
    loop = CleanupLoop(
        [recorder.step("rooms", fail=True), recorder.step("catalog")], interval_seconds=3600
    )
    assert loop.run_once() == {"rooms": False, "catalog": True}


def test_start_twice_and_stop_without_start_are_harmless() -> None:
    recorder = Recorder()
    loop = CleanupLoop([recorder.step("rooms")], interval_seconds=3600)
    assert loop.stop()  # never started
    loop.start()
    loop.start()
    assert recorder.wait_for(lambda calls: len(calls) >= 1)
    time.sleep(0.05)
    assert recorder.calls == ["rooms"]  # one thread, one run, not two
    assert loop.stop()
