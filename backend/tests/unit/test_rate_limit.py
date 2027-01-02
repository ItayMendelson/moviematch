"""core/rate_limit: sliding window of failures (D-38, D-64).

Sign-in uses 5 failures per email in 10 minutes (taste-profile-and-recommendations 2.5); the
endpoint and its 429 response come with task 5.1.
"""

import threading

import pytest

from app.core.rate_limit import SlidingWindowLimiter

WINDOW = 600.0  # 10 minutes


class FakeMonotonic:
    def __init__(self) -> None:
        self.value = 1000.0

    def __call__(self) -> float:
        return self.value


def _sign_in_limiter(clock: FakeMonotonic) -> SlidingWindowLimiter:
    return SlidingWindowLimiter(max_failures=5, window_seconds=WINDOW, clock=clock)


def test_req_2_5_sixth_attempt_is_blocked_after_five_failures() -> None:
    """taste-profile-and-recommendations 2.5"""
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    for _ in range(4):
        limiter.record_failure("ada@example.test")
        clock.value += 1
    assert not limiter.is_blocked("ada@example.test")  # the 5th attempt is still processed
    limiter.record_failure("ada@example.test")
    assert limiter.is_blocked("ada@example.test")  # the 6th attempt gets 429


def test_req_2_5_block_ends_when_the_ten_minutes_have_passed() -> None:
    """taste-profile-and-recommendations 2.5

    The block lasts until the oldest of the five failures is 10 minutes old.
    """
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    first = clock.value
    for _ in range(5):
        limiter.record_failure("ada@example.test")
        clock.value += 10
    clock.value = first + WINDOW - 0.001
    assert limiter.is_blocked("ada@example.test")
    clock.value = first + WINDOW
    assert not limiter.is_blocked("ada@example.test")


def test_req_2_5_failures_older_than_the_window_do_not_count() -> None:
    """taste-profile-and-recommendations 2.5"""
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    for _ in range(4):
        limiter.record_failure("ada@example.test")
    clock.value += WINDOW
    limiter.record_failure("ada@example.test")
    assert not limiter.is_blocked("ada@example.test")


def test_req_2_5_checking_a_blocked_key_does_not_extend_the_block() -> None:
    """taste-profile-and-recommendations 2.5

    A request answered with 429 is not recorded as a failure, so asking cannot extend it.
    """
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    first = clock.value
    for _ in range(5):
        limiter.record_failure("ada@example.test")
    for _ in range(20):
        clock.value += 1
        assert limiter.is_blocked("ada@example.test")
    clock.value = first + WINDOW
    assert not limiter.is_blocked("ada@example.test")


def test_keys_are_independent() -> None:
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    for _ in range(5):
        limiter.record_failure("ada@example.test")
    assert limiter.is_blocked("ada@example.test")
    assert not limiter.is_blocked("bob@example.test")


def test_stale_keys_are_removed_at_most_once_per_window() -> None:
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    for i in range(100):
        limiter.record_failure(f"user{i}@example.test")
    assert limiter.tracked_keys == 100
    clock.value += WINDOW - 1
    limiter.is_blocked("someone@example.test")
    assert limiter.tracked_keys == 100  # no sweep yet, and the failures are still current
    clock.value += 1
    limiter.is_blocked("someone@example.test")
    assert limiter.tracked_keys == 0  # one sweep after a full window removed every stale key


def test_concurrent_failures_are_all_counted() -> None:
    clock = FakeMonotonic()
    limiter = SlidingWindowLimiter(max_failures=1000, window_seconds=WINDOW, clock=clock)
    threads = [
        threading.Thread(target=lambda: [limiter.record_failure("k") for _ in range(19)])
        for _ in range(50)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert not limiter.is_blocked("k")  # 50 x 19 = 950 failures
    limiter.record_failure("k")
    limiter.record_failure("k")
    assert not limiter.is_blocked("k")  # 952
    for _ in range(48):
        limiter.record_failure("k")
    assert limiter.is_blocked("k")  # exactly 1000


def test_req_2_5_try_begin_counts_the_attempt_and_refuses_the_sixth() -> None:
    """taste-profile-and-recommendations 2.5 (D-65)"""
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    tickets = [limiter.try_begin("ada@example.com") for _ in range(5)]
    assert all(t is not None for t in tickets)
    assert limiter.try_begin("ada@example.com") is None
    clock.value += WINDOW
    assert limiter.try_begin("ada@example.com") is not None


def test_req_2_5_refused_try_begin_records_nothing() -> None:
    """taste-profile-and-recommendations 2.5 (a 429 never extends the block)"""
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    first = clock.value
    for _ in range(5):
        limiter.try_begin("k")
    for _ in range(50):
        clock.value += 1
        assert limiter.try_begin("k") is None
    clock.value = first + WINDOW
    assert limiter.try_begin("k") is not None


def test_cancel_removes_only_its_own_entry() -> None:
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    for _ in range(4):
        limiter.try_begin("k")
        clock.value += 1
    success = limiter.try_begin("k")
    assert success is not None
    limiter.cancel(success)  # a successful attempt: the four failures stay
    assert not limiter.is_blocked("k")
    limiter.try_begin("k")
    assert limiter.is_blocked("k")


def test_cancel_after_the_window_is_harmless() -> None:
    clock = FakeMonotonic()
    limiter = _sign_in_limiter(clock)
    ticket = limiter.try_begin("k")
    assert ticket is not None
    clock.value += WINDOW
    assert not limiter.is_blocked("k")  # the entry has expired and the key is gone
    limiter.cancel(ticket)
    assert limiter.tracked_keys == 0


def test_req_2_5_parallel_try_begin_gives_exactly_five_tickets() -> None:
    """taste-profile-and-recommendations 2.5 (D-65)"""
    limiter = _sign_in_limiter(FakeMonotonic())
    barrier = threading.Barrier(50)
    results: list[bool] = []
    lock = threading.Lock()

    def attempt() -> None:
        barrier.wait()
        granted = limiter.try_begin("k") is not None
        with lock:
            results.append(granted)

    threads = [threading.Thread(target=attempt) for _ in range(50)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert results.count(True) == 5


@pytest.mark.parametrize(("failures", "window"), [(0, 600.0), (5, 0.0)])
def test_invalid_limits_are_rejected(failures: int, window: float) -> None:
    with pytest.raises(ValueError):
        SlidingWindowLimiter(max_failures=failures, window_seconds=window)
