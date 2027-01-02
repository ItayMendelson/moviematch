"""Password hashing with argon2id (taste-profile-and-recommendations 1.3, D-37, D-65).

The library default is RFC 9106's low-memory profile (64 MiB per hash). A semaphore allows at
most [4] hashes or verifications at a time, so the thread pool cannot use gigabytes of memory.
Callers hash and verify before they open a write transaction and after they leave the rate
limiter, so no thread ever waits for the semaphore while it holds the write lock or the
limiter lock.
"""

import secrets
import threading
from typing import Protocol

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

MAX_PARALLEL_HASHES = 4


class Hasher(Protocol):
    def hash(self, password: str | bytes, *, salt: bytes | None = None) -> str: ...

    def verify(self, hash: str | bytes, password: str | bytes) -> bool: ...


class PasswordHashing:
    def __init__(self, hasher: Hasher | None = None, max_parallel: int = MAX_PARALLEL_HASHES):
        self._hasher: Hasher = hasher if hasher is not None else PasswordHasher()
        self._slots = threading.BoundedSemaphore(max_parallel)
        # Verified against when the email is unknown, so both paths cost one verification (2.3).
        self._dummy_hash = self.hash(secrets.token_urlsafe(16))

    def hash(self, password: str) -> str:
        with self._slots:
            return self._hasher.hash(password)

    def verify(self, password_hash: str, password: str) -> bool:
        """True if the password matches. A corrupt stored hash raises, because that is a bug."""
        with self._slots:
            try:
                return self._hasher.verify(password_hash, password)
            except VerifyMismatchError:
                return False

    def verify_dummy(self, password: str) -> None:
        """Spend the same time as a real verification; the result is ignored."""
        self.verify(self._dummy_hash, password)
