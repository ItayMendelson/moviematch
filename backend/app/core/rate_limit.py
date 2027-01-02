"""In-memory sliding-window failure counter (`structure.md`, core/rate_limit; D-38).

A key is blocked while it has `max_failures` failures within the last `window_seconds`. The
caller records a failure only for requests that it actually processed and that failed, so an
answer of 429 is never recorded and cannot extend the block. One lock protects the counters,
because FastAPI runs plain `def` endpoints in a thread pool (D-59).

Used for sign-in per email (taste-profile-and-recommendations 2.5, task 5.1) and for Room joins
per Client (movie-night-rooms 2.9, its task 3.2).
"""

import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class AttemptTicket:
    """A provisional failure recorded by `try_begin`; `cancel` removes exactly this entry."""

    key: str
    at: float


class SlidingWindowLimiter:
    def __init__(
        self,
        max_failures: int,
        window_seconds: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if max_failures < 1 or window_seconds <= 0:
            raise ValueError("max_failures must be at least 1 and window_seconds positive.")
        self._max_failures = max_failures
        self._window = window_seconds
        self._clock = clock
        self._failures: dict[str, deque[float]] = {}
        self._lock = threading.Lock()
        self._last_sweep = clock()

    def is_blocked(self, key: str) -> bool:
        with self._lock:
            now = self._clock()
            self._sweep_if_due(now)
            failures = self._current(key, now)
            return failures is not None and len(failures) >= self._max_failures

    def record_failure(self, key: str) -> None:
        with self._lock:
            now = self._clock()
            self._sweep_if_due(now)
            failures = self._current(key, now)
            if failures is None:
                failures = deque(maxlen=self._max_failures)
                self._failures[key] = failures
            failures.append(now)

    def try_begin(self, key: str) -> AttemptTicket | None:
        """Check and count an attempt in one locked step (D-65).

        Returns None when the key is blocked; nothing is recorded then, so a 429 never extends
        the block. Otherwise the attempt is recorded as a failure right away, so parallel
        attempts cannot all pass the check before any of them is counted. The caller cancels
        the ticket when the attempt turns out not to be a failure.
        """
        with self._lock:
            now = self._clock()
            self._sweep_if_due(now)
            failures = self._current(key, now)
            if failures is not None and len(failures) >= self._max_failures:
                return None
            if failures is None:
                failures = deque(maxlen=self._max_failures)
                self._failures[key] = failures
            failures.append(now)
            return AttemptTicket(key=key, at=now)

    def cancel(self, ticket: AttemptTicket) -> None:
        """Remove only this ticket's entry. Other failures of the key stay: this is no reset."""
        with self._lock:
            failures = self._failures.get(ticket.key)
            if failures is None:
                return
            try:
                failures.remove(ticket.at)
            except ValueError:
                return  # already outside the window
            if not failures:
                del self._failures[ticket.key]

    @property
    def tracked_keys(self) -> int:
        with self._lock:
            return len(self._failures)

    def _current(self, key: str, now: float) -> deque[float] | None:
        """The key's failures inside the window; drops older ones and forgets an empty key."""
        failures = self._failures.get(key)
        if failures is None:
            return None
        cutoff = now - self._window
        while failures and failures[0] <= cutoff:
            failures.popleft()
        if not failures:
            del self._failures[key]
            return None
        return failures

    def _sweep_if_due(self, now: float) -> None:
        """Forget keys whose failures have all expired, at most once per window."""
        if now - self._last_sweep < self._window:
            return
        self._last_sweep = now
        for key in list(self._failures):
            self._current(key, now)
