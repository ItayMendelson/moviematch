"""No password, password hash, Session token or email in responses or logs
(taste-profile-and-recommendations 1.3, 9.4; `security-privacy.md`, Logs; D-65)."""

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.db import write_transaction
from app.models import User
from tests.accounts_support import (
    ADA_EMAIL,
    ADA_PHRASE,
    register,
    session_token,
    sign_in,
    with_session,
)
from tests.conftest import START

WRONG = "wrong-password-marker-9"
HASH_MARKER = "stored-hash-marker"


def test_req_9_4_no_secrets_in_responses_or_logs(
    app: FastAPI, caplog: pytest.LogCaptureFixture
) -> None:
    """taste-profile-and-recommendations 9.4, 1.3

    Every account flow runs with all loggers, including SQLAlchemy's, at DEBUG. The log must
    show the SQL (so logging was really on) but no email, password, hash or token. Response
    bodies hold none of them either; the token is only in the Set-Cookie header.
    """
    caplog.set_level(logging.DEBUG)
    caplog.set_level(logging.DEBUG, logger="sqlalchemy.engine")
    client = TestClient(app)
    responses: list[Response] = []

    responses.append(register(client))
    first_token = session_token(responses[-1])
    responses.append(register(with_session(client, None)))  # 409 EMAIL_TAKEN
    responses.append(with_session(client, first_token).get("/api/me"))
    responses.append(client.post("/api/me/privacy-notice"))
    responses.append(client.post("/api/auth/sign-out"))
    responses.append(sign_in(with_session(client, None), password=WRONG))
    responses.append(sign_in(client, email="nobody@example.org", password=WRONG))
    responses.append(sign_in(client))
    second_token = session_token(responses[-1])
    responses.append(with_session(client, second_token).post("/api/auth/sign-out"))

    with app.state.session_factory() as db:
        password_hash = db.scalars(select(User.password_hash)).one()

    secrets_ = [ADA_EMAIL, ADA_PHRASE, WRONG, password_hash, first_token, second_token]
    assert "INSERT INTO users" in caplog.text  # SQL logging was on
    assert "SELECT" in caplog.text
    for secret in secrets_:
        assert secret not in caplog.text, "a secret or personal value appears in the log"
        for response in responses:
            assert secret not in response.text, "a secret appears in a response body"
    assert [r.status_code for r in responses] == [201, 409, 200, 200, 204, 401, 401, 200, 204]


def test_sql_error_texts_hide_parameters(app: FastAPI) -> None:
    """hide_parameters also keeps values out of database exception texts (D-65)."""

    def add_ada() -> None:
        with app.state.session_factory() as db, write_transaction(db):
            db.add(
                User(
                    email=ADA_EMAIL, display_name="Ada", password_hash=HASH_MARKER, created_at=START
                )
            )

    add_ada()
    with pytest.raises(IntegrityError) as info:
        add_ada()
    assert ADA_EMAIL not in str(info.value)
    assert HASH_MARKER not in str(info.value)
