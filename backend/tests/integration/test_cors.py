"""CORS: only the configured frontend origin may make cross-origin requests.

Covers the CORS half of taste 11.2. The cookie attributes are tested in test_auth.py; the
Session cookie set at sign-in comes with task 5.1.
"""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

FRONTEND_ORIGIN = "http://frontend.test:8080"
OTHER_ORIGIN = "http://evil.test"
PATH = "/api/openapi.json"


def _client() -> TestClient:
    settings = Settings(database_url="sqlite://", frontend_origin=FRONTEND_ORIGIN)
    return TestClient(create_app(settings))


def _preflight(client: TestClient, origin: str) -> tuple[int, str | None]:
    response = client.options(
        PATH,
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )
    return response.status_code, response.headers.get("access-control-allow-origin")


def test_req_11_2_preflight_from_configured_origin_is_allowed() -> None:
    """taste-profile-and-recommendations 11.2"""
    status, allowed = _preflight(_client(), FRONTEND_ORIGIN)
    assert status == 200
    assert allowed == FRONTEND_ORIGIN


def test_req_11_2_preflight_from_other_origin_is_refused() -> None:
    """taste-profile-and-recommendations 11.2"""
    status, allowed = _preflight(_client(), OTHER_ORIGIN)
    assert status == 400
    assert allowed is None


def test_req_11_2_simple_request_from_other_origin_gets_no_cors_header() -> None:
    """taste-profile-and-recommendations 11.2"""
    response = _client().get(PATH, headers={"Origin": OTHER_ORIGIN})
    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers


def test_req_11_2_simple_request_from_configured_origin_gets_cors_header() -> None:
    """taste-profile-and-recommendations 11.2"""
    response = _client().get(PATH, headers={"Origin": FRONTEND_ORIGIN})
    assert response.headers.get("access-control-allow-origin") == FRONTEND_ORIGIN
    assert response.headers.get("access-control-allow-credentials") == "true"
