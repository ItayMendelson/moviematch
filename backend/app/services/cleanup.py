"""The background cleanup loop (`structure.md`, services/cleanup; D-28, D-36, D-59, D-68).

One thread runs the steps once at startup and then every [10] minutes: it deletes expired Rooms
(`movie-night-rooms` 5.1) and purges old cached Movie data (`MovieCatalog.purge_expired`, D-28,
D-72 (6)). Each step runs on its own: a failing step does not stop the next one or the loop.

The log holds only step names, counts and the exception type, never Room Codes, names, tokens
or exception texts, which can contain any of them.

Stopping sets an event that also ends the wait between runs, so shutdown never waits for the
interval; it waits only for a step that is running at that moment.
"""

import logging
import threading
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from app.services.movie_catalog import MovieCatalog
from app.services.room_expiry import RoomExpiry

logger = logging.getLogger(__name__)

CLEANUP_INTERVAL_SECONDS = 10 * 60  # [10] minutes, D-36
STOP_TIMEOUT_SECONDS = 5.0


@dataclass(frozen=True)
class CleanupStep:
    """One cleanup task. `run` returns counts for the log, for example {"deleted": 3}."""

    name: str
    run: Callable[[], Mapping[str, int]]


class CleanupLoop:
    def __init__(
        self,
        steps: Sequence[CleanupStep],
        interval_seconds: float = CLEANUP_INTERVAL_SECONDS,
    ) -> None:
        self._steps = tuple(steps)
        self._interval = interval_seconds
        self._stop = threading.Event()
        self._first_run = threading.Event()
        self._thread: threading.Thread | None = None

    @property
    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def run_once(self) -> dict[str, bool]:
        """Run every step once. Returns, per step, whether it succeeded."""
        results: dict[str, bool] = {}
        for step in self._steps:
            try:
                counts = step.run()
            except Exception as error:  # one failing step must not stop the others
                logger.warning("Cleanup step %s failed: %s", step.name, type(error).__name__)
                results[step.name] = False
                continue
            summary = ", ".join(f"{key}={value}" for key, value in counts.items())
            logger.info("Cleanup step %s: %s", step.name, summary or "done")
            results[step.name] = True
        return results

    def start(self) -> None:
        """Start the thread. The first run happens at once; a second call does nothing."""
        if self.is_running:
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="cleanup-loop", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = STOP_TIMEOUT_SECONDS) -> bool:
        """Stop the thread. True when it has ended (or never ran)."""
        self._stop.set()
        thread = self._thread
        if thread is None:
            return True
        thread.join(timeout)
        if thread.is_alive():
            logger.warning("The cleanup loop did not stop within %.0f seconds.", timeout)
            return False
        self._thread = None
        return True

    def wait_first_run(self, timeout: float) -> bool:
        """For tests and the startup log: wait until the first run has finished."""
        return self._first_run.wait(timeout)

    def _loop(self) -> None:
        while not self._stop.is_set():
            self.run_once()
            self._first_run.set()
            if self._stop.wait(self._interval):  # ends at once when stop() is called
                break


def default_cleanup_steps(expiry: RoomExpiry, catalog: MovieCatalog) -> list[CleanupStep]:
    """The two steps of the app: expired Rooms (5.1) and old cached Movie data (D-28)."""

    def rooms() -> Mapping[str, int]:
        return {"deleted": expiry.delete_expired()}

    def movie_data() -> Mapping[str, int]:
        purged = catalog.purge_expired()
        return {"lists": purged.lists, "movies": purged.movies, "genres": purged.genres}

    return [CleanupStep("rooms", rooms), CleanupStep("catalog", movie_data)]
