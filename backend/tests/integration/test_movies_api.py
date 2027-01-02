"""GET /api/movies/search and GET /api/genres (taste task 3.2), with injected providers.

Providers here are FakeProvider, a counting wrapper, or a TmdbProvider on httpx.MockTransport.
Nothing reaches the network: the autouse guard in conftest.py fails any real request.
"""

from collections.abc import Callable, Iterator, Sequence
from typing import Any, cast

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.auth import SESSION_COOKIE, create_session
from app.core.config import Settings
from app.core.db import write_transaction
from app.main import create_app
from app.models import User
from app.providers.base import Movie, MovieDataProvider
from app.providers.fake import DEFAULT_ENTRIES, FakeEntry, FakeProvider
from app.providers.tmdb import TmdbProvider
from app.services.movie_catalog import GENRES_TTL, LIST_TTL, MovieCatalog
from tests.conftest import START, FixedClock
from tests.providers_support import CountingProvider, load_tmdb_fixture

UNAVAILABLE = {
    "error": {
        "code": "PROVIDER_UNAVAILABLE",
        "message": "Movie data is temporarily unavailable. Please try again.",
    }
}
NOT_SIGNED_IN = {"error": {"code": "NOT_SIGNED_IN", "message": "Please sign in."}}
FAKE_HASH = "not-a-real-hash"
GUEST_TOKEN = "synthetic-guest-token"  # noqa: S105
ADULT_TITLES = {e.movie.title for e in DEFAULT_ENTRIES if e.adult}
TOKEN = "synthetic-token-not-a-real-secret"  # noqa: S105


def guest_lookup(_db: Session, tokens: Sequence[str]) -> frozenset[tuple[int, int]]:
    return frozenset({(1, 1)}) if GUEST_TOKEN in tokens else frozenset()


AppBuilder = Callable[..., FastAPI]


@pytest.fixture
def build_app(settings: Settings, clock: FixedClock) -> Iterator[AppBuilder]:
    apps: list[FastAPI] = []

    def build(provider: MovieDataProvider | None = None, **kwargs: Any) -> FastAPI:
        app = create_app(
            settings, clock=clock, guest_lookup=guest_lookup, provider=provider, **kwargs
        )
        apps.append(app)
        return app

    yield build
    for app in apps:
        app.state.engine.dispose()


def sign_in(client: TestClient) -> None:
    app = cast(FastAPI, client.app)
    with app.state.session_factory() as db, write_transaction(db):
        user = User(
            email="ada@example.test", display_name="Ada", password_hash=FAKE_HASH, created_at=START
        )
        db.add(user)
        db.flush()
        token = create_session(db, user.id, app.state.clock.now(), days=7)
    client.cookies.set(SESSION_COOKIE, token)


def join_as_guest(client: TestClient) -> None:
    client.cookies.set("mm_guest_ABC123", GUEST_TOKEN)


@pytest.fixture
def fake_app(build_app: AppBuilder) -> FastAPI:
    return build_app(FakeProvider())


@pytest.fixture
def user_client(fake_app: FastAPI) -> TestClient:
    client = TestClient(fake_app)
    sign_in(client)
    return client


@pytest.fixture
def guest_client(fake_app: FastAPI) -> TestClient:
    client = TestClient(fake_app)
    join_as_guest(client)
    return client


def tmdb_provider(handler: Callable[[httpx.Request], httpx.Response]) -> TmdbProvider:
    return TmdbProvider(TOKEN, transport=httpx.MockTransport(handler))


# --- Actors and request shape ---


@pytest.mark.parametrize("path", ["/api/movies/search?q=Synthetic", "/api/genres"])
def test_anonymous_requests_are_rejected_with_401(fake_app: FastAPI, path: str) -> None:
    """taste-profile-and-recommendations design 3.1: any signed-in Actor; D-35 step 2"""
    response = TestClient(fake_app).get(path)
    assert response.status_code == 401
    assert response.json() == NOT_SIGNED_IN


def test_a_registered_user_can_search_and_list_genres(user_client: TestClient) -> None:
    """taste-profile-and-recommendations design 3.1: any signed-in Actor"""
    assert user_client.get("/api/movies/search", params={"q": "Synthetic"}).status_code == 200
    assert user_client.get("/api/genres").status_code == 200


def test_req_3_12_a_guest_can_search_and_list_genres(guest_client: TestClient) -> None:
    """movie-night-rooms 3.12, 3.14: a Guest has the same Session Preference options"""
    search = guest_client.get("/api/movies/search", params={"q": "Quiet Robot"})
    assert search.status_code == 200
    assert [m["title"] for m in search.json()["movies"]] == ["The Quiet Robot"]
    assert guest_client.get("/api/genres").status_code == 200


def test_an_unknown_guest_token_is_anonymous(fake_app: FastAPI) -> None:
    """security-privacy.md, Actor resolution: a token that opens no Room is not a Guest"""
    client = TestClient(fake_app)
    client.cookies.set("mm_guest_ABC123", "wrong-token")
    assert client.get("/api/genres").status_code == 401


@pytest.mark.parametrize("params", [{}, {"q": "x" * 101}])
def test_a_missing_or_overlong_query_is_400_invalid_input(
    user_client: TestClient, params: dict[str, str]
) -> None:
    """structure.md error precedence step 1: request shape (D-72: at most [100] characters)"""
    response = user_client.get("/api/movies/search", params=params)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_INPUT"


def test_request_shape_is_checked_before_sign_in(fake_app: FastAPI) -> None:
    """structure.md error precedence: step 1 (400) comes before step 2 (401)"""
    assert TestClient(fake_app).get("/api/movies/search").status_code == 400


def test_a_query_of_the_maximum_length_is_accepted(user_client: TestClient) -> None:
    """D-72: [100] characters"""
    assert user_client.get("/api/movies/search", params={"q": "x" * 100}).status_code == 200


# --- Results ---


def test_req_3_12_search_returns_title_year_and_poster_url(build_app: AppBuilder) -> None:
    """movie-night-rooms 3.12, 3.13: title, year and poster; a missing poster is null"""
    entries = [
        FakeEntry(Movie(1, "Synthetic With Poster", 2020, "/synthetic.jpg", frozenset({1}))),
        FakeEntry(Movie(2, "Synthetic Without Poster", None, None, frozenset({1}))),
    ]
    client = TestClient(build_app(FakeProvider(entries)))
    sign_in(client)
    body = client.get("/api/movies/search", params={"q": "synthetic"}).json()
    assert body == {
        "movies": [
            {
                "id": 1,
                "title": "Synthetic With Poster",
                "year": 2020,
                "poster_url": "https://image.tmdb.org/t/p/w342/synthetic.jpg",
            },
            {"id": 2, "title": "Synthetic Without Poster", "year": None, "poster_url": None},
        ]
    }


def test_a_search_without_matches_is_an_empty_list_not_an_error(user_client: TestClient) -> None:
    """movie-night-rooms 3.12: the provider answered, so no match is a normal result"""
    response = user_client.get("/api/movies/search", params={"q": "no such title"})
    assert (response.status_code, response.json()) == (200, {"movies": []})


def test_a_blank_query_returns_an_empty_list_without_a_provider_call(build_app: AppBuilder) -> None:
    """movie-data-api.md rule 7"""
    provider = CountingProvider()
    client = TestClient(build_app(provider))
    sign_in(client)
    response = client.get("/api/movies/search", params={"q": "   "})
    assert (response.status_code, response.json()) == (200, {"movies": []})
    assert provider.count() == 0


def test_repeated_searches_are_served_from_the_cache_for_24_hours(
    build_app: AppBuilder, clock: FixedClock
) -> None:
    """movie-data-api.md, Caching (D-28)"""
    provider = CountingProvider()
    client = TestClient(build_app(provider))
    sign_in(client)
    first = client.get("/api/movies/search", params={"q": "Synthetic"}).json()
    assert client.get("/api/movies/search", params={"q": "synthetic"}).json() == first
    assert provider.count("search_movies") == 1
    clock.advance(LIST_TTL)
    client.get("/api/movies/search", params={"q": "Synthetic"})
    assert provider.count("search_movies") == 2


def test_the_genre_list_is_sorted_and_served_from_the_database_while_fresh(
    build_app: AppBuilder, clock: FixedClock
) -> None:
    """movie-night-rooms 6.1 (design 3.4): no provider call while the stored list is fresh"""
    provider = CountingProvider()
    client = TestClient(build_app(provider))
    sign_in(client)
    body = client.get("/api/genres").json()
    names = [g["name"] for g in body["genres"]]
    assert names and names == sorted(names)
    assert set(body["genres"][0]) == {"id", "name"}
    assert client.get("/api/genres").json() == body
    assert provider.count("list_genres") == 1
    clock.advance(GENRES_TTL)
    client.get("/api/genres")
    assert provider.count("list_genres") == 2


def test_the_catalog_is_shared_by_the_app_and_uses_the_injected_provider(
    build_app: AppBuilder,
) -> None:
    """D-72: the provider is injected, so tests and the offline demo control it"""
    provider = CountingProvider()
    app = build_app(provider)
    catalog: MovieCatalog = app.state.catalog
    catalog.popular()
    assert provider.count("popular") == 1


# --- Adult content through the API (D-40) ---


def test_req_3_15_search_never_returns_adult_movies_from_fake_provider(
    user_client: TestClient,
) -> None:
    """movie-night-rooms 3.15 (BR-21, D-40)"""
    movies = user_client.get("/api/movies/search", params={"q": "Synthetic"}).json()["movies"]
    assert movies
    assert not ADULT_TITLES & {m["title"] for m in movies}
    adult_only = user_client.get("/api/movies/search", params={"q": "Synthetic Adult"})
    assert adult_only.json() == {"movies": []}


def test_req_3_15_search_drops_adult_items_even_when_the_server_returns_them(
    build_app: AppBuilder,
) -> None:
    """movie-night-rooms 3.15 (BR-21, D-40): the whole chain from HTTP response to API answer

    The mocked TMDB ignores `include_adult=false` and sends an adult item anyway.
    """
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=load_tmdb_fixture("list_page.json"))

    client = TestClient(build_app(tmdb_provider(handler)))
    sign_in(client)
    response = client.get("/api/movies/search", params={"q": "synthetic fixture"})
    assert response.status_code == 200
    assert [m["id"] for m in response.json()["movies"]] == [9101, 9103, 9107]  # not 9102, 9108
    assert seen[0].url.params["include_adult"] == "false"
    assert seen[0].url.path == "/3/search/movie"


# --- Provider failures (10.2, 6.1) ---


@pytest.mark.parametrize(
    "respond",
    [
        lambda _r: httpx.Response(503),
        lambda _r: httpx.Response(429),
        lambda _r: httpx.Response(200, content=b"{not json"),
        lambda _r: httpx.Response(200, content=b"null"),
    ],
    ids=["5xx", "429", "malformed-json", "unreadable"],
)
@pytest.mark.parametrize("path", ["/api/movies/search?q=Synthetic", "/api/genres"])
def test_req_10_2_a_provider_failure_gives_503_and_never_an_empty_list(
    build_app: AppBuilder,
    respond: Callable[[httpx.Request], httpx.Response],
    path: str,
) -> None:
    """taste-profile-and-recommendations 10.2; movie-night-rooms 6.1: exact 503 body"""
    client = TestClient(build_app(tmdb_provider(respond)))
    sign_in(client)
    response = client.get(path)
    assert response.status_code == 503
    assert response.json() == UNAVAILABLE


def test_req_10_2_a_timeout_after_the_retries_gives_503(build_app: AppBuilder) -> None:
    """taste-profile-and-recommendations 10.1, 10.2; movie-night-rooms 6.1, 6.4"""
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        raise httpx.ReadTimeout("synthetic timeout", request=request)

    client = TestClient(build_app(tmdb_provider(handler)))
    sign_in(client)
    response = client.get("/api/movies/search", params={"q": "Synthetic"})
    assert (response.status_code, response.json()) == (503, UNAVAILABLE)
    assert len(calls) == 3  # the first attempt and two retries (rule 10)


def test_req_10_2_503_does_not_leak_provider_details_or_the_token(build_app: AppBuilder) -> None:
    """taste-profile-and-recommendations 10.2, 11.3 (API side: error bodies and headers)"""
    client = TestClient(
        build_app(tmdb_provider(lambda _r: httpx.Response(500, text=f"secret {TOKEN}")))
    )
    sign_in(client)
    response = client.get("/api/genres")
    assert TOKEN not in response.text
    assert TOKEN not in str(response.headers)


def test_a_failure_is_not_cached_and_the_next_request_can_succeed(build_app: AppBuilder) -> None:
    """taste-profile-and-recommendations 10.2"""
    state = {"fail": True}

    def handler(_r: httpx.Request) -> httpx.Response:
        if state["fail"]:
            return httpx.Response(503)
        return httpx.Response(200, json=load_tmdb_fixture("list_page.json"))

    client = TestClient(build_app(tmdb_provider(handler)))
    sign_in(client)
    assert client.get("/api/movies/search", params={"q": "synthetic"}).status_code == 503
    state["fail"] = False
    assert client.get("/api/movies/search", params={"q": "synthetic"}).status_code == 200


def test_req_6_1_a_stale_genre_list_with_an_outage_gives_503_and_keeps_the_stored_list(
    build_app: AppBuilder, clock: FixedClock
) -> None:
    """movie-night-rooms 6.1, 6.3 (catalog side: the last loaded list stays available)"""
    provider = CountingProvider()
    app = build_app(provider)
    client = TestClient(app)
    sign_in(client)
    loaded = client.get("/api/genres").json()["genres"]
    clock.advance(GENRES_TTL)
    provider.fail = True
    response = client.get("/api/genres")
    assert (response.status_code, response.json()) == (503, UNAVAILABLE)
    stored = app.state.catalog.stored_genres()
    assert [{"id": g.id, "name": g.name} for g in stored] == loaded


def test_req_10_3_startup_and_sign_in_state_need_no_provider(build_app: AppBuilder) -> None:
    """taste-profile-and-recommendations 10.3 (PARTIAL coverage only)

    A provider that fails on every call is injected. Starting the app and resolving the Actor
    of a signed-in request make no provider call.

    Not covered here: registration, sign-in, sign-out and account deletion do not exist yet.
    Their tests with a failing provider belong to Taste task 5 (5.1, 5.4) for the first three
    and to Taste task 10 for account deletion.
    """
    provider = CountingProvider()
    provider.fail = True
    app = build_app(provider)
    with TestClient(app) as client:  # runs the startup and shutdown of the app
        sign_in(client)
        assert client.get("/api/docs").status_code == 200
        assert client.get("/api/does-not-exist").status_code == 404
    assert provider.count() == 0
