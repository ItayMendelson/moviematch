"""Register an account (taste-profile-and-recommendations Requirement 1)."""

import threading

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import Settings
from app.main import create_app
from app.models import User
from tests.accounts_support import (
    ADA_EMAIL,
    ADA_PHRASE,
    register,
    session_token,
    sign_in,
    with_session,
)
from tests.conftest import FixedClock

WRONG_PHRASE = "wrong-password"


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app)


def _users(app: FastAPI) -> list[User]:
    with app.state.session_factory() as db:
        return list(db.scalars(select(User)))


def _error(response: object) -> tuple[int, str, str]:
    body = response.json()  # type: ignore[attr-defined]
    return response.status_code, body["error"]["code"], body["error"]["message"]  # type: ignore[attr-defined]


def test_req_1_1_registration_creates_the_user_and_signs_them_in(
    app: FastAPI, client: TestClient
) -> None:
    """taste-profile-and-recommendations 1.1"""
    response = register(client)
    assert response.status_code == 201
    (user,) = _users(app)
    assert response.json() == {
        "id": user.id,
        "display_name": "Ada",
        "notice_acknowledged": False,
    }
    assert user.email == ADA_EMAIL
    me = with_session(client, session_token(response)).get("/api/me")
    assert me.status_code == 200
    assert me.json()["id"] == user.id


@pytest.mark.parametrize("name", ["A", "x" * 40, "  Ada  ", " " + "y" * 40 + " "])
def test_req_1_2_display_name_of_1_to_40_characters_is_accepted(
    app: FastAPI, client: TestClient, name: str
) -> None:
    """taste-profile-and-recommendations 1.2

    Leading and trailing spaces are removed first (D-65).
    """
    response = register(client, display_name=name)
    assert response.status_code == 201
    assert response.json()["display_name"] == name.strip()
    assert _users(app)[0].display_name == name.strip()


@pytest.mark.parametrize("name", ["", "   ", "x" * 41, " " + "z" * 41 + " "])
def test_req_1_2_display_name_outside_1_to_40_characters_is_rejected(
    app: FastAPI, client: TestClient, name: str
) -> None:
    """taste-profile-and-recommendations 1.2, 1.6"""
    status, code, message = _error(register(client, display_name=name))
    assert (status, code) == (400, "INVALID_INPUT")
    assert "'display_name'" in message
    assert _users(app) == []


def test_req_1_3_only_an_argon2id_hash_of_the_password_is_stored(
    app: FastAPI, client: TestClient
) -> None:
    """taste-profile-and-recommendations 1.3"""
    register(client)
    (user,) = _users(app)
    assert user.password_hash.startswith("$argon2id$")
    assert ADA_PHRASE not in user.password_hash


def test_req_1_3_production_hasher_settings(database_url: str, clock: FixedClock) -> None:
    """taste-profile-and-recommendations 1.3

    Uses the real default hasher (argon2-cffi's RFC 9106 low-memory profile), not the fast
    test hasher: registering and signing in work, and the stored hash records those settings.
    """
    settings = Settings(database_url=database_url, frontend_origin="http://x.example.com")
    app = create_app(settings, clock=clock)
    try:
        client = TestClient(app)
        assert register(client).status_code == 201
        assert _users(app)[0].password_hash.startswith("$argon2id$v=19$m=65536,t=3,p=4$")
        assert sign_in(with_session(client, None)).status_code == 200
        assert sign_in(with_session(client, None), password=WRONG_PHRASE).status_code == 401
    finally:
        app.state.engine.dispose()


@pytest.mark.parametrize("second", [ADA_EMAIL, "ADA@Example.COM", "  ada@example.com  "])
def test_req_1_5_already_registered_email_gets_email_taken(
    app: FastAPI, client: TestClient, second: str
) -> None:
    """taste-profile-and-recommendations 1.5

    The same address in other letter case or with spaces is the same account (D-65).
    """
    assert register(client).status_code == 201
    status, code, _ = _error(register(with_session(client, None), email=second))
    assert (status, code) == (409, "EMAIL_TAKEN")
    assert len(_users(app)) == 1


def test_req_1_5_parallel_registrations_give_one_account_and_one_email_taken(
    app: FastAPI,
) -> None:
    """taste-profile-and-recommendations 1.5

    Two requests for the same email at the same moment: one 201, one 409, never a 500.
    """
    barrier = threading.Barrier(2)
    statuses: list[int] = []
    lock = threading.Lock()

    def attempt() -> None:
        client = TestClient(app)
        barrier.wait()
        status = register(client).status_code
        with lock:
            statuses.append(status)

    threads = [threading.Thread(target=attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(statuses) == [201, 409]
    assert len(_users(app)) == 1


@pytest.mark.parametrize(
    ("field", "body"),
    [
        ("display_name", {"display_name": "", "email": ADA_EMAIL, "password": ADA_PHRASE}),
        ("email", {"display_name": "Ada", "email": "not-an-email", "password": ADA_PHRASE}),
        ("password", {"display_name": "Ada", "email": ADA_EMAIL, "password": "short"}),
        ("display_name", {"email": ADA_EMAIL, "password": ADA_PHRASE}),
        ("email", {"display_name": "Ada", "email": 42, "password": ADA_PHRASE}),
    ],
)
def test_req_1_6_invalid_field_gets_invalid_input_naming_the_field(
    app: FastAPI, client: TestClient, field: str, body: dict[str, object]
) -> None:
    """taste-profile-and-recommendations 1.6"""
    response = client.post("/api/auth/register", json=body)
    status, code, message = _error(response)
    assert (status, code) == (400, "INVALID_INPUT")
    assert f"'{field}'" in message
    assert _users(app) == []


@pytest.mark.parametrize(
    "name",
    [
        "\u0000abc",  # NUL at the start; str.strip() keeps it
        "Ada\u0000",  # NUL at the end
        "Ada\nLovelace",  # newline inside the name
        "Ada\u007f",  # DEL
        "Ada\u0085Lovelace",  # NEL, a C1 control character
    ],
)
def test_req_1_6_display_name_with_control_characters_gets_invalid_input(
    app: FastAPI, client: TestClient, name: str
) -> None:
    """taste-profile-and-recommendations 1.6

    Control characters (Unicode category Cc) are refused, with the same rule as Guest names
    (`movie-night-rooms` 2.8, D-65). Without it such a name is stored and later breaks the
    length CHECK of `participants`, which gives a 500 when the user creates or joins a Room.
    """
    status, code, message = _error(register(client, display_name=name))
    assert (status, code) == (400, "INVALID_INPUT")
    assert "'display_name'" in message
    assert _users(app) == []


@pytest.mark.parametrize("name", ["אדה לאבלייס", "Ada 🎬", "Zoë Ångström", "  דנה  "])
def test_req_1_2_names_in_other_scripts_and_with_an_emoji_are_accepted(
    app: FastAPI, client: TestClient, name: str
) -> None:
    """taste-profile-and-recommendations 1.2

    The control-character rule refuses only categories Cc and Cs: Hebrew, accented Latin
    letters and an emoji stay valid, and the stored name is the typed one, trimmed.
    """
    response = register(client, display_name=name)
    assert response.status_code == 201
    assert _users(app)[0].display_name == name.strip()


def test_req_1_7_unknown_field_gets_invalid_input(app: FastAPI, client: TestClient) -> None:
    """taste-profile-and-recommendations 1.7"""
    body = {"display_name": "Ada", "email": ADA_EMAIL, "password": ADA_PHRASE, "admin": True}
    status, code, message = _error(client.post("/api/auth/register", json=body))
    assert (status, code) == (400, "INVALID_INPUT")
    assert "'admin'" in message
    assert _users(app) == []


@pytest.mark.parametrize("email", ["ada@example.com", "Ada.Lovelace+mm@example.org"])
def test_req_1_8_syntactically_valid_email_is_accepted(
    app: FastAPI, client: TestClient, email: str
) -> None:
    """taste-profile-and-recommendations 1.8

    The address is stored lowercase.
    """
    assert register(client, email=email).status_code == 201
    assert _users(app)[0].email == email.lower()


@pytest.mark.parametrize(
    "email",
    ["no-at-sign", "ada@@example.com", "ada@example", "a b@example.com", "ada@", "@example.com"],
)
def test_req_1_8_syntactically_invalid_email_is_rejected(
    app: FastAPI, client: TestClient, email: str
) -> None:
    """taste-profile-and-recommendations 1.8, 1.6"""
    status, code, message = _error(register(client, email=email))
    assert (status, code) == (400, "INVALID_INPUT")
    assert "'email'" in message
    assert email not in message
    assert _users(app) == []


@pytest.mark.parametrize(("password", "status"), [("x" * 7, 400), ("x" * 8, 201)])
def test_req_1_9_password_needs_at_least_8_characters(
    client: TestClient, password: str, status: int
) -> None:
    """taste-profile-and-recommendations 1.9"""
    response = register(client, password=password)
    assert response.status_code == status
    if status == 400:
        assert "'password'" in response.json()["error"]["message"]


@pytest.mark.parametrize(("password", "status"), [("x" * 128, 201), ("x" * 129, 400)])
def test_password_longer_than_128_characters_is_rejected(
    client: TestClient, password: str, status: int
) -> None:
    """D-65: at most [128] characters, so a request cannot hash a very long string."""
    assert register(client, password=password).status_code == status
