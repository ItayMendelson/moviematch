"""core/errors: one error shape for every response (structure.md, D-35 step 1, D-64)."""

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict

from app.core.errors import AppError

SENT_VALUE = "SENT-VALUE-7f3a"
EXCEPTION_MARKER = "secret-marker-in-exception-text"


class StrictBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str
    age: int


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    @app.get("/api/test/app-error")
    def app_error() -> None:
        raise AppError(409, "SOME_STATE", "Some state message.")

    @app.post("/api/test/strict")
    def strict(body: StrictBody) -> dict[str, str]:
        return {"email": body.email}

    @app.get("/api/test/crash")
    def crash() -> None:
        raise RuntimeError(EXCEPTION_MARKER)

    return TestClient(app)


def _error(response_json: object) -> dict[str, str]:
    assert isinstance(response_json, dict)
    assert set(response_json) == {"error"}
    error = response_json["error"]
    assert set(error) == {"code", "message"}
    return error


def test_app_error_uses_the_error_shape(client: TestClient) -> None:
    response = client.get("/api/test/app-error")
    assert response.status_code == 409
    assert _error(response.json()) == {"code": "SOME_STATE", "message": "Some state message."}


def test_missing_field_is_400_invalid_input_naming_the_field(client: TestClient) -> None:
    response = client.post("/api/test/strict", json={"age": 3})
    assert response.status_code == 400
    error = _error(response.json())
    assert error["code"] == "INVALID_INPUT"
    assert "'email'" in error["message"]


def test_wrong_type_names_the_field_but_not_the_value(client: TestClient) -> None:
    response = client.post("/api/test/strict", json={"email": "a@b.test", "age": SENT_VALUE})
    assert response.status_code == 400
    error = _error(response.json())
    assert error["code"] == "INVALID_INPUT"
    assert "'age'" in error["message"]
    assert SENT_VALUE not in response.text


def test_unknown_field_is_400_invalid_input(client: TestClient) -> None:
    response = client.post(
        "/api/test/strict", json={"email": "a@b.test", "age": 3, "admin": SENT_VALUE}
    )
    assert response.status_code == 400
    error = _error(response.json())
    assert error["code"] == "INVALID_INPUT"
    assert "'admin'" in error["message"]
    assert SENT_VALUE not in response.text


def test_malformed_json_is_400_invalid_input(client: TestClient) -> None:
    response = client.post(
        "/api/test/strict",
        content=b'{"email": ' + SENT_VALUE.encode(),
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 400
    assert _error(response.json())["code"] == "INVALID_INPUT"
    assert SENT_VALUE not in response.text


def test_unknown_route_is_404_not_found(client: TestClient) -> None:
    response = client.get("/api/does-not-exist")
    assert response.status_code == 404
    assert _error(response.json())["code"] == "NOT_FOUND"


def test_wrong_method_is_405_method_not_allowed(client: TestClient) -> None:
    response = client.get("/api/test/strict")
    assert response.status_code == 405
    assert _error(response.json())["code"] == "METHOD_NOT_ALLOWED"
    assert "POST" in response.headers.get("allow", "")


def test_unexpected_exception_is_500_without_details_in_body_or_logs(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    response = client.get("/api/test/crash")
    assert response.status_code == 500
    assert _error(response.json())["code"] == "INTERNAL_ERROR"
    assert EXCEPTION_MARKER not in response.text
    assert "RuntimeError" in caplog.text
    assert EXCEPTION_MARKER not in caplog.text
