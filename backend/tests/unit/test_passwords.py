"""Password hashing: argon2id, the production settings and the parallel cap (D-37, D-65)."""

import threading
import time

from app.services.passwords import MAX_PARALLEL_HASHES, PasswordHashing


def test_production_settings_hash_with_argon2id_rfc9106_low_memory() -> None:
    """taste-profile-and-recommendations 1.3

    The real default hasher, not the fast test hasher.
    """
    hashing = PasswordHashing()
    stored = hashing.hash("correct-horse-42")
    assert stored.startswith("$argon2id$v=19$m=65536,t=3,p=4$")
    assert "correct-horse-42" not in stored
    assert hashing.verify(stored, "correct-horse-42") is True
    assert hashing.verify(stored, "wrong-password") is False


class SlowHasher:
    """Counts how many calls run at the same time."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.active = 0
        self.max_active = 0

    def _enter(self) -> None:
        with self._lock:
            self.active += 1
            self.max_active = max(self.max_active, self.active)
        time.sleep(0.02)
        with self._lock:
            self.active -= 1

    def hash(self, password: str | bytes, *, salt: bytes | None = None) -> str:
        self._enter()
        return "h"

    def verify(self, hash: str | bytes, password: str | bytes) -> bool:
        self._enter()
        return True


def test_at_most_four_hashes_run_at_the_same_time() -> None:
    slow = SlowHasher()
    hashing = PasswordHashing(slow)
    slow.max_active = 0
    threads = [
        threading.Thread(target=hashing.hash if i % 2 else hashing.verify_dummy, args=("pw",))
        for i in range(16)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert MAX_PARALLEL_HASHES == 4
    assert 1 < slow.max_active <= 4
