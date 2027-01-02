"""Helpers for the account tests. All data is synthetic; addresses use example.com and
example.org (RFC 2606), because email-validator rejects reserved names such as .test."""

import threading
from collections.abc import Callable

from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from httpx import Response

from app.core.auth import SESSION_COOKIE

ADA_EMAIL = "ada@example.com"
ADA_PHRASE = "correct-horse-42"
ADA_NAME = "Ada"


class SpyHasher:
    """A fast argon2id hasher that counts verifications and can run a hook before each one."""

    def __init__(self) -> None:
        self._inner = PasswordHasher(time_cost=1, memory_cost=8, parallelism=1)
        self._lock = threading.Lock()
        self.verify_calls = 0
        self.before_verify: Callable[[], None] | None = None

    def hash(self, password: str | bytes, *, salt: bytes | None = None) -> str:
        return self._inner.hash(password, salt=salt)

    def verify(self, hash: str | bytes, password: str | bytes) -> bool:
        with self._lock:
            self.verify_calls += 1
        if self.before_verify is not None:
            self.before_verify()
        return self._inner.verify(hash, password)


def register(
    client: TestClient,
    email: str = ADA_EMAIL,
    password: str = ADA_PHRASE,
    display_name: str = ADA_NAME,
) -> Response:
    return client.post(
        "/api/auth/register",
        json={"display_name": display_name, "email": email, "password": password},
    )


def sign_in(client: TestClient, email: str = ADA_EMAIL, password: str = ADA_PHRASE) -> Response:
    return client.post("/api/auth/sign-in", json={"email": email, "password": password})


def session_token(response: Response) -> str:
    token = response.cookies.get(SESSION_COOKIE)
    assert token, "no mm_session cookie in the response"
    return token


def with_session(client: TestClient, token: str | None) -> TestClient:
    client.cookies.clear()
    if token:
        client.cookies.set(SESSION_COOKIE, token)
    return client


def cookie_attributes(set_cookie: str) -> dict[str, str]:
    parts = [p.strip() for p in set_cookie.split(";")]
    return {p.split("=", 1)[0].lower(): p for p in parts[1:]}
