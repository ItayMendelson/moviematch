"""Sign in and sign out (taste-profile-and-recommendations Requirement 2; D-64, D-65)."""

import threading
from collections.abc import Iterator
from datetime import timedelta

import pytest
from argon2 import PasswordHasher
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from app.core.auth import Guest, get_actor, hash_token
from app.core.config import Settings
from app.core.db import write_transaction
from app.core.rate_limit import SlidingWindowLimiter
from app.main import create_app
from app.models import User, UserSession
from app.services.passwords import PasswordHashing
from tests.accounts_support import (
    ADA_EMAIL,
    ADA_PHRASE,
    SpyHasher,
    cookie_attributes,
    register,
    session_token,
    sign_in,
    with_session,
)
from tests.conftest import FakeMonotonic, FixedClock

WRONG = "wrong-password-1"
WINDOW = 600.0


@pytest.fixture
def spy() -> SpyHasher:
    return SpyHasher()


@pytest.fixture
def spy_app(
    settings: Settings, clock: FixedClock, monotonic: FakeMonotonic, spy: SpyHasher
) -> Iterator[FastAPI]:
    app = create_app(
        settings,
        clock=clock,
        password_hashing=PasswordHashing(spy),
        sign_in_rate_limiter=SlidingWindowLimiter(5, WINDOW, clock=monotonic),
    )
    yield app
    app.state.engine.dispose()


@pytest.fixture
def client(spy_app: FastAPI) -> TestClient:
    client = TestClient(spy_app)
    assert register(client).status_code == 201
    client.cookies.clear()
    return client


def _code(response: object) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]  # type: ignore[attr-defined]


def test_req_2_1_correct_credentials_start_a_session_in_a_secure_cookie(
    client: TestClient,
) -> None:
    """taste-profile-and-recommendations 2.1, 11.2"""
    response = sign_in(client)
    assert response.status_code == 200
    assert response.json()["display_name"] == "Ada"
    attributes = cookie_attributes(response.headers["set-cookie"])
    assert "httponly" in attributes
    assert attributes["samesite"].lower() == "samesite=lax"
    assert attributes["path"] == "Path=/"
    token = session_token(response)
    assert with_session(client, token).get("/api/me").status_code == 200


def test_req_2_1_email_letter_case_does_not_matter(client: TestClient) -> None:
    """taste-profile-and-recommendations 2.1 (one email normalization, D-65)"""
    assert sign_in(client, email="  ADA@Example.com ").status_code == 200


def test_req_2_2_after_sign_out_the_cookie_no_longer_grants_access(
    spy_app: FastAPI, client: TestClient
) -> None:
    """taste-profile-and-recommendations 2.2, 2.6"""
    token = session_token(sign_in(client))
    response = with_session(client, token).post("/api/auth/sign-out")
    assert response.status_code == 204
    assert 'mm_session=""' in response.headers["set-cookie"]
    assert _code(with_session(client, token).get("/api/me")) == (401, "NOT_SIGNED_IN")
    assert _code(with_session(client, token).post("/api/auth/sign-out")) == (401, "NOT_SIGNED_IN")
    with spy_app.state.session_factory() as db:
        hashes = set(db.scalars(select(UserSession.token_hash)))
    assert hash_token(token) not in hashes
    assert len(hashes) == 1  # only the Session from registering remains


def test_sign_in_while_signed_in_starts_a_new_session_and_keeps_the_old(
    client: TestClient,
) -> None:
    """D-65: the earlier Session stays until it ends."""
    first = session_token(sign_in(client))
    second = session_token(sign_in(with_session(client, first)))
    assert first != second
    assert with_session(client, first).get("/api/me").status_code == 200
    assert with_session(client, second).get("/api/me").status_code == 200


def test_req_2_3_unknown_email_and_wrong_password_get_the_same_answer(
    client: TestClient, spy: SpyHasher
) -> None:
    """taste-profile-and-recommendations 2.3

    Same status, code and message, and each path runs exactly one argon2 verification, so the
    response time is similar.
    """
    spy.verify_calls = 0
    unknown = sign_in(client, email="nobody@example.org")
    assert spy.verify_calls == 1
    wrong = sign_in(client, password=WRONG)
    assert spy.verify_calls == 2
    assert unknown.status_code == wrong.status_code == 401
    assert unknown.json() == wrong.json()
    assert unknown.json()["error"] == {
        "code": "INVALID_CREDENTIALS",
        "message": "Email or password is incorrect.",
    }
    assert "set-cookie" not in unknown.headers
    assert "set-cookie" not in wrong.headers


@pytest.mark.parametrize(
    ("method", "path"),
    [("get", "/api/me"), ("post", "/api/me/privacy-notice"), ("post", "/api/auth/sign-out")],
)
def test_req_2_4_registered_user_endpoints_without_session_get_not_signed_in(
    client: TestClient, method: str, path: str
) -> None:
    """taste-profile-and-recommendations 2.4"""
    for token in (None, "not-a-real-token"):
        response = getattr(with_session(client, token), method)(path)
        assert _code(response) == (401, "NOT_SIGNED_IN")


def test_req_2_5_sixth_attempt_after_five_failures_gets_too_many_attempts(
    client: TestClient, spy: SpyHasher
) -> None:
    """taste-profile-and-recommendations 2.5

    The 6th attempt is refused even with the right password, without checking it.
    """
    for _ in range(5):
        assert _code(sign_in(client, password=WRONG)) == (401, "INVALID_CREDENTIALS")
    spy.verify_calls = 0
    assert _code(sign_in(client)) == (429, "TOO_MANY_ATTEMPTS")
    assert spy.verify_calls == 0


def test_req_2_5_block_ends_when_the_ten_minutes_have_passed(
    client: TestClient, monotonic: FakeMonotonic
) -> None:
    """taste-profile-and-recommendations 2.5"""
    first = monotonic.value
    for _ in range(5):
        sign_in(client, password=WRONG)
        monotonic.value += 1
    monotonic.value = first + WINDOW - 0.001
    assert sign_in(client).status_code == 429
    monotonic.value = first + WINDOW
    assert sign_in(client).status_code == 200


def test_req_2_5_refused_attempts_do_not_extend_the_block(
    client: TestClient, monotonic: FakeMonotonic
) -> None:
    """taste-profile-and-recommendations 2.5 (a 429 is not a failure, D-64)"""
    first = monotonic.value
    for _ in range(5):
        sign_in(client, password=WRONG)
    for _ in range(10):
        monotonic.value += 30
        assert sign_in(client, password=WRONG).status_code == 429
    monotonic.value = first + WINDOW
    assert sign_in(client).status_code == 200


def test_req_2_5_success_does_not_reset_earlier_failures(client: TestClient) -> None:
    """taste-profile-and-recommendations 2.5 (no reset, D-64)

    Four failures, one success, one failure: five failures in the window, so the next
    attempt is refused.
    """
    for _ in range(4):
        sign_in(client, password=WRONG)
    assert sign_in(client).status_code == 200
    assert sign_in(client, password=WRONG).status_code == 401
    assert sign_in(client).status_code == 429


def test_req_2_5_all_spellings_of_one_email_share_one_counter(client: TestClient) -> None:
    """taste-profile-and-recommendations 2.5 (one email normalization, D-65)"""
    for email in [ADA_EMAIL, "ADA@example.com", " Ada@Example.com", "ada@EXAMPLE.COM", ADA_EMAIL]:
        assert sign_in(client, email=email, password=WRONG).status_code == 401
    assert sign_in(client, email="Ada@example.com").status_code == 429


def test_req_2_5_unknown_emails_are_limited_too(client: TestClient) -> None:
    """taste-profile-and-recommendations 2.5"""
    for _ in range(5):
        assert sign_in(client, email="nobody@example.org").status_code == 401
    assert sign_in(client, email="nobody@example.org").status_code == 429


def test_req_2_5_parallel_wrong_attempts_reach_at_most_five_checks(
    spy_app: FastAPI, client: TestClient, spy: SpyHasher
) -> None:
    """taste-profile-and-recommendations 2.5 (D-65)

    Twenty simultaneous wrong attempts: the limiter counts each attempt before its password is
    checked, so at most five reach argon2 and the rest get 429.
    """
    spy.verify_calls = 0
    barrier = threading.Barrier(20)
    statuses: list[int] = []
    lock = threading.Lock()

    def attempt() -> None:
        own = TestClient(spy_app)
        barrier.wait()
        status = sign_in(own, password=WRONG).status_code
        with lock:
            statuses.append(status)

    threads = [threading.Thread(target=attempt) for _ in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert spy.verify_calls <= 5
    assert statuses.count(401) == spy.verify_calls
    assert statuses.count(429) == 20 - spy.verify_calls
    assert sign_in(client).status_code == 429


def test_req_2_5_an_unexpected_error_is_not_counted_as_a_failure(
    client: TestClient, spy: SpyHasher
) -> None:
    """taste-profile-and-recommendations 2.5 (D-65): only wrong credentials count."""

    def crash() -> None:
        raise RuntimeError("synthetic failure")

    spy.before_verify = crash
    assert _code(sign_in(client, password=WRONG)) == (500, "INTERNAL_ERROR")
    spy.before_verify = None
    for _ in range(5):
        assert sign_in(client, password=WRONG).status_code == 401
    assert sign_in(client, password=WRONG).status_code == 429


@pytest.mark.parametrize(
    "body",
    [
        {"email": "a" * 309 + "@example.com", "password": ADA_PHRASE},  # 321 characters
        {"email": ADA_EMAIL, "password": "x" * 129},
        {"email": ADA_EMAIL},
        {"email": ADA_EMAIL, "password": 12345678},
        {"email": ADA_EMAIL, "password": ADA_PHRASE, "remember": True},
    ],
)
def test_malformed_sign_in_gets_invalid_input_and_touches_no_counter(
    spy_app: FastAPI, client: TestClient, spy: SpyHasher, body: dict[str, object]
) -> None:
    """D-65: lengths are limited, and a malformed body gets 400 before the rate limit."""
    spy.verify_calls = 0
    assert _code(client.post("/api/auth/sign-in", json=body)) == (400, "INVALID_INPUT")
    assert spy.verify_calls == 0
    assert spy_app.state.sign_in_limiter.tracked_keys == 0


def test_malformed_sign_in_gets_400_even_while_the_email_is_blocked(client: TestClient) -> None:
    """D-65: request shape is checked first."""
    for _ in range(5):
        sign_in(client, password=WRONG)
    response = client.post("/api/auth/sign-in", json={"email": ADA_EMAIL, "password": 1})
    assert _code(response) == (400, "INVALID_INPUT")


def test_account_deleted_after_the_password_check_gets_invalid_credentials(
    spy_app: FastAPI, client: TestClient, spy: SpyHasher
) -> None:
    """D-65: the user is checked again inside the write transaction, so the answer is 401,
    not 500, and no Session is created."""

    def delete_ada() -> None:
        with spy_app.state.session_factory() as db, write_transaction(db):
            db.execute(delete(User).where(User.email == ADA_EMAIL))

    spy.before_verify = delete_ada
    assert _code(sign_in(client)) == (401, "INVALID_CREDENTIALS")
    with spy_app.state.session_factory() as db:
        assert db.scalars(select(UserSession)).all() == []


def test_req_2_7_session_on_api_me_ends_more_than_seven_days_after_sign_in(
    client: TestClient, clock: FixedClock
) -> None:
    """taste-profile-and-recommendations 2.7, 2.6"""
    token = session_token(sign_in(client))
    clock.advance(timedelta(days=7))
    assert with_session(client, token).get("/api/me").status_code == 200
    clock.advance(timedelta(seconds=1))
    assert _code(with_session(client, token).get("/api/me")) == (401, "NOT_SIGNED_IN")


def test_guest_sign_out_gets_guest_not_allowed(spy_app: FastAPI, client: TestClient) -> None:
    spy_app.dependency_overrides[get_actor] = lambda: Guest(participations=frozenset({(1, 1)}))
    assert _code(client.post("/api/auth/sign-out")) == (403, "GUEST_NOT_ALLOWED")


def test_fast_test_hasher_is_still_argon2id() -> None:
    assert (
        PasswordHasher(time_cost=1, memory_cost=8, parallelism=1).hash("x").startswith("$argon2id$")
    )
