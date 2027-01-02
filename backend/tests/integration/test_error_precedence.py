"""Error precedence steps 1 to 3 (structure.md, D-35): request shape, then signed in, then
Actor type. FastAPI runs dependencies before it raises body validation errors, so this holds
only because get_actor never raises and the endpoint checks the Actor itself."""

from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict

from app.core.auth import Actor, Guest, get_actor, require_registered_user


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: str


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    @app.put("/api/test/thing")
    def put_thing(body: Body, actor: Annotated[Actor, Depends(get_actor)]) -> dict[str, str]:
        require_registered_user(actor)
        return {"value": body.value}

    return TestClient(app)


def _code(client: TestClient, body: object) -> tuple[int, str]:
    response = client.put("/api/test/thing", json=body)
    return response.status_code, response.json()["error"]["code"]


def test_malformed_request_without_session_gets_400_before_401(client: TestClient) -> None:
    assert _code(client, {"value": 1, "extra": True}) == (400, "INVALID_INPUT")


def test_valid_request_without_session_gets_401(client: TestClient) -> None:
    assert _code(client, {"value": "x"}) == (401, "NOT_SIGNED_IN")


def test_malformed_request_from_a_guest_gets_400_before_403(
    app: FastAPI, client: TestClient
) -> None:
    app.dependency_overrides[get_actor] = lambda: Guest(participations=frozenset({(1, 1)}))
    assert _code(client, {}) == (400, "INVALID_INPUT")
    assert _code(client, {"value": "x"}) == (403, "GUEST_NOT_ALLOWED")
