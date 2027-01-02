"""TmdbProvider against httpx.MockTransport with synthetic fixtures (taste task 3.3).

No test here contacts TMDB or uses real provider data. The fixtures in tests/fixtures/tmdb/ are
invented and only have TMDB's response shape.

These are adapter-level tests. Application behavior that depends on `MovieCatalog`, the services
or the endpoints (tasks 3.2, 7 and 8, and the rooms and group specs) is tested in those tasks.
"""

import json
import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest

from app.providers.base import (
    Genre,
    Movie,
    MovieDataProvider,
    ProviderUnavailable,
    poster_url,
)
from app.providers.tmdb import MAX_RETRIES, TIMEOUT_SECONDS, TmdbProvider

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "tmdb"
TOKEN = "synthetic-token-not-a-real-secret"  # noqa: S105
MOVIE_ID = 9201
# One body that every call can read, for tests that only look at the request.
GENERIC_BODY = {"results": [], "genres": [], "id": MOVIE_ID, "title": "Synthetic Generic"}

Handler = Callable[[httpx.Request], httpx.Response]
Call = Callable[[TmdbProvider], Any]


def fixture(name: str) -> Any:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def ok(body: Any) -> httpx.Response:
    # Explicit content: `json=None` would send an empty body, not the JSON literal `null`.
    return httpx.Response(200, content=json.dumps(body).encode())


class Recorder:
    """Wraps a handler and remembers every request the provider sends."""

    def __init__(self, handler: Handler) -> None:
        self.handler = handler
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self.handler(request)


def make(handler: Handler) -> tuple[TmdbProvider, Recorder]:
    recorder = Recorder(handler)
    return TmdbProvider(TOKEN, transport=httpx.MockTransport(recorder)), recorder


def serving(body: Any) -> tuple[TmdbProvider, Recorder]:
    return make(lambda _request: ok(body))


# The seven calls of the interface, each with arguments.
CALLS: dict[str, Call] = {
    "search_movies": lambda p: p.search_movies("synthetic", 2),
    "get_movie": lambda p: p.get_movie(MOVIE_ID),
    "list_genres": lambda p: p.list_genres(),
    "popular": lambda p: p.popular(3),
    "recommendations": lambda p: p.recommendations(MOVIE_ID),
    "similar": lambda p: p.similar(MOVIE_ID),
    "discover_by_genres": lambda p: p.discover_by_genres([2, 1], 2),
}
LIST_CALLS = ["search_movies", "popular", "recommendations", "similar", "discover_by_genres"]
# Calls that return Movies from a `results` list, with the TMDB path they use.
PATHS = {
    "search_movies": "/3/search/movie",
    "get_movie": f"/3/movie/{MOVIE_ID}",
    "list_genres": "/3/genre/movie/list",
    "popular": "/3/movie/popular",
    "recommendations": f"/3/movie/{MOVIE_ID}/recommendations",
    "similar": f"/3/movie/{MOVIE_ID}/similar",
    "discover_by_genres": "/3/discover/movie",
}


def test_tmdb_provider_implements_the_interface() -> None:
    """movie-data-api.md, Adapter interface: all seven methods exist."""
    provider: MovieDataProvider = TmdbProvider(TOKEN)
    assert set(CALLS) <= set(dir(provider))


# --- Normalization and missing fields (10.4) ---


def test_req_10_4_list_items_without_id_or_title_are_dropped() -> None:
    """taste-profile-and-recommendations 10.4"""
    provider, _ = serving(fixture("list_page.json"))
    ids = [m.id for m in provider.popular()]
    # Dropped: no ID, no title, blank title, text ID, non-object items, adult items.
    assert ids == [9101, 9103, 9107]


def test_req_10_4_missing_optional_fields_are_allowed() -> None:
    """taste-profile-and-recommendations 10.4"""
    provider, _ = serving(fixture("list_page.json"))
    by_id = {m.id: m for m in provider.popular()}
    assert by_id[9103] == Movie(9103, "Synthetic Fixture Bare", None, None, frozenset())
    # Unparsable year, poster without a leading slash and non-integer genre IDs are ignored.
    assert by_id[9107] == Movie(9107, "Synthetic Fixture Odd Fields", None, None, frozenset({2, 3}))


def test_req_10_4_list_item_is_normalized_to_a_movie() -> None:
    """taste-profile-and-recommendations 10.4"""
    provider, _ = serving(fixture("list_page.json"))
    first = provider.popular()[0]
    assert first == Movie(
        9101, "Synthetic Fixture One", 2019, "/synthetic-one.jpg", frozenset({1, 6})
    )
    assert poster_url(first.poster_path) == "https://image.tmdb.org/t/p/w342/synthetic-one.jpg"
    assert poster_url(None) is None


def test_req_10_4_details_are_normalized_and_bad_genres_are_ignored() -> None:
    """taste-profile-and-recommendations 10.4"""
    provider, recorder = serving(fixture("movie_details.json"))
    movie = provider.get_movie(MOVIE_ID)
    assert movie == Movie(
        MOVIE_ID, "Synthetic Details One", 2014, "/synthetic-details.jpg", frozenset({2, 3})
    )
    assert recorder.requests[0].url.path == f"/3/movie/{MOVIE_ID}"


def test_req_10_4_details_without_optional_fields_still_give_a_movie() -> None:
    """taste-profile-and-recommendations 10.4"""
    provider, _ = serving({"id": 9300, "title": "Synthetic Minimal"})
    assert provider.get_movie(9300) == Movie(9300, "Synthetic Minimal", None, None, frozenset())


@pytest.mark.parametrize("body", [{"id": 9300}, {"title": "Synthetic No Id"}, {}, [], "text"])
def test_req_10_2_details_without_required_fields_are_unreadable(body: Any) -> None:
    """taste-profile-and-recommendations 10.2, 10.4"""
    provider, _ = serving(body)
    with pytest.raises(ProviderUnavailable):
        provider.get_movie(9300)


def test_req_10_4_genres_without_id_or_name_are_dropped() -> None:
    """taste-profile-and-recommendations 10.4"""
    provider, recorder = serving(fixture("genres.json"))
    assert provider.list_genres() == [Genre(1, "Action"), Genre(2, "Comedy")]
    assert recorder.requests[0].url.path == "/3/genre/movie/list"


# --- Unreadable responses (10.2) ---


@pytest.mark.parametrize("name", LIST_CALLS + ["list_genres"])
@pytest.mark.parametrize("body", [{}, {"results": "not a list", "genres": "x"}, [], None, "text"])
def test_req_10_2_response_without_a_result_list_is_unreadable(name: str, body: Any) -> None:
    """taste-profile-and-recommendations 10.2"""
    provider, _ = serving(body)
    with pytest.raises(ProviderUnavailable):
        CALLS[name](provider)


@pytest.mark.parametrize("name", list(CALLS))
def test_req_10_2_malformed_json_is_unavailable_without_retry(name: str) -> None:
    """taste-profile-and-recommendations 10.2"""
    provider, recorder = make(lambda _r: httpx.Response(200, content=b"{not json"))
    with pytest.raises(ProviderUnavailable):
        CALLS[name](provider)
    assert len(recorder.requests) == 1  # a readable failure is not transient, so no retry


def test_req_10_2_empty_body_is_unavailable() -> None:
    """taste-profile-and-recommendations 10.2"""
    provider, _ = make(lambda _r: httpx.Response(200, content=b""))
    with pytest.raises(ProviderUnavailable):
        provider.popular()


def test_req_10_2_json_null_with_http_200_is_unreadable_not_an_unknown_id() -> None:
    """taste-profile-and-recommendations 10.2: only a real HTTP 404 means "unknown ID" """
    provider, recorder = make(lambda _r: httpx.Response(200, content=b"null"))
    with pytest.raises(ProviderUnavailable):
        provider.get_movie(MOVIE_ID)
    assert len(recorder.requests) == 1


def test_req_10_2_details_for_a_different_movie_id_are_unreadable() -> None:
    """taste-profile-and-recommendations 10.2: the returned ID must match the requested ID"""
    provider, _ = serving(fixture("movie_details.json"))  # its ID is MOVIE_ID
    with pytest.raises(ProviderUnavailable):
        provider.get_movie(MOVIE_ID + 1)


@pytest.mark.parametrize("bad_id", ["9201", 9201.0, True, None, -9201, 0])
def test_req_10_2_details_with_an_unusable_id_are_unreadable(bad_id: Any) -> None:
    """taste-profile-and-recommendations 10.2"""
    provider, _ = serving({**fixture("movie_details.json"), "id": bad_id})
    with pytest.raises(ProviderUnavailable):
        provider.get_movie(MOVIE_ID)


@pytest.mark.parametrize("status", [200, 403])
def test_req_10_2_only_http_404_gives_none_from_get_movie(status: int) -> None:
    """taste-profile-and-recommendations 10.2"""
    provider, _ = make(lambda _r: httpx.Response(status, content=b"{}"))
    with pytest.raises(ProviderUnavailable):
        provider.get_movie(MOVIE_ID)


@pytest.mark.parametrize(
    "flag", [0, 0.0, 1, "false", "", "no", "true", True, None, [], {}, [False]]
)
def test_req_5_10_and_8_10_malformed_or_true_adult_flags_drop_the_item(flag: Any) -> None:
    """taste-profile-and-recommendations 5.10, 8.10: only `false` or no flag is accepted.

    `0` equals `False` in Python, so an equality check would let it through.
    """
    item = {"id": 9400, "title": "Synthetic Flag Case", "adult": flag}
    provider, _ = serving({"results": [item]})
    assert provider.popular() == []


def test_req_5_10_and_8_10_boolean_false_and_a_missing_flag_are_kept() -> None:
    """taste-profile-and-recommendations 5.10, 8.10"""
    items = [
        {"id": 9401, "title": "Synthetic Explicit False", "adult": False},
        {"id": 9402, "title": "Synthetic Missing Flag"},
    ]
    provider, _ = serving({"results": items})
    assert [m.id for m in provider.popular()] == [9401, 9402]


# --- HTTP statuses (10.1, 10.2) ---


@pytest.mark.parametrize("name", list(CALLS))
def test_req_10_2_http_429_is_unavailable_and_not_retried(name: str) -> None:
    """taste-profile-and-recommendations 10.2"""
    provider, recorder = make(lambda _r: httpx.Response(429, headers={"Retry-After": "1"}))
    with pytest.raises(ProviderUnavailable):
        CALLS[name](provider)
    assert len(recorder.requests) == 1


def test_req_10_2_http_404_on_get_movie_means_unknown_id() -> None:
    """taste-profile-and-recommendations 10.2; movie-data-api.md: HTTP 404 becomes None"""
    provider, recorder = make(lambda _r: httpx.Response(404, json={"status_code": 34}))
    assert provider.get_movie(MOVIE_ID) is None
    assert len(recorder.requests) == 1


@pytest.mark.parametrize("name", [n for n in CALLS if n != "get_movie"])
def test_req_10_2_http_404_on_any_other_call_is_unavailable(name: str) -> None:
    """taste-profile-and-recommendations 10.2 (D-71: only get_movie maps 404 to a result)"""
    provider, recorder = make(lambda _r: httpx.Response(404))
    with pytest.raises(ProviderUnavailable):
        CALLS[name](provider)
    assert len(recorder.requests) == 1


@pytest.mark.parametrize("status", [400, 401, 403, 422])
def test_req_10_2_other_client_errors_are_unavailable_and_not_retried(status: int) -> None:
    """taste-profile-and-recommendations 10.2"""
    provider, recorder = make(lambda _r: httpx.Response(status))
    with pytest.raises(ProviderUnavailable):
        provider.popular()
    assert len(recorder.requests) == 1


@pytest.mark.parametrize("name", list(CALLS))
@pytest.mark.parametrize("status", [500, 502, 503, 504])
def test_req_10_1_http_5xx_is_retried_twice_then_unavailable(name: str, status: int) -> None:
    """taste-profile-and-recommendations 10.1, 10.2"""
    provider, recorder = make(lambda _r: httpx.Response(status))
    with pytest.raises(ProviderUnavailable):
        CALLS[name](provider)
    assert MAX_RETRIES == 2
    assert len(recorder.requests) == 3  # the first attempt and two retries, never more


@pytest.mark.parametrize("name", list(CALLS))
@pytest.mark.parametrize(
    "error", [httpx.ReadTimeout, httpx.ConnectTimeout, httpx.ConnectError, httpx.PoolTimeout]
)
def test_req_10_1_timeouts_and_connection_errors_are_retried_twice(
    name: str, error: type[httpx.TransportError]
) -> None:
    """taste-profile-and-recommendations 10.1, 10.2"""

    def fail(request: httpx.Request) -> httpx.Response:
        raise error("synthetic failure", request=request)

    provider, recorder = make(fail)
    with pytest.raises(ProviderUnavailable):
        CALLS[name](provider)
    assert len(recorder.requests) == 3


def test_req_10_1_a_call_succeeds_on_the_last_allowed_retry() -> None:
    """taste-profile-and-recommendations 10.1"""
    outcomes: list[Callable[[httpx.Request], httpx.Response]] = [
        lambda _r: httpx.Response(503),
        _raise_timeout,
        lambda _r: ok(fixture("list_page.json")),
    ]
    provider, recorder = make(lambda request: outcomes[len(recorder.requests) - 1](request))
    assert [m.id for m in provider.popular()] == [9101, 9103, 9107]
    assert len(recorder.requests) == 3


def _raise_timeout(request: httpx.Request) -> httpx.Response:
    raise httpx.ReadTimeout("synthetic timeout", request=request)


def test_req_10_1_a_retry_repeats_the_same_request() -> None:
    """taste-profile-and-recommendations 10.1"""
    provider, recorder = make(lambda _r: httpx.Response(500))
    with pytest.raises(ProviderUnavailable):
        provider.discover_by_genres([3, 1])
    assert len({str(r.url) for r in recorder.requests}) == 1


@pytest.mark.parametrize("name", list(CALLS))
def test_req_10_1_every_attempt_has_a_timeout_of_at_most_five_seconds(name: str) -> None:
    """taste-profile-and-recommendations 10.1 (movie-data-api.md rule 10: [5] s)"""
    provider, recorder = serving(GENERIC_BODY)
    CALLS[name](provider)
    timeout = recorder.requests[0].extensions["timeout"]
    assert TIMEOUT_SECONDS <= 5.0
    assert set(timeout) == {"connect", "read", "write", "pool"}
    assert all(value is not None and 0 < value <= 5.0 for value in timeout.values())


# --- Adult content (5.10, 8.10, D-40) ---


@pytest.mark.parametrize("name", LIST_CALLS)
def test_req_5_10_and_8_10_adult_movies_are_dropped_from_every_list(name: str) -> None:
    """taste-profile-and-recommendations 5.10, 8.10;
    movie-night-rooms 3.15 (search); group-recommendations-and-voting 2.12 (pool sources)

    The mock server ignores `include_adult=false` and returns adult items anyway, so only the
    adapter's own filter can remove them (D-40).
    """
    provider, _ = serving(fixture("list_page.json"))
    ids = [m.id for m in CALLS[name](provider)]
    assert 9102 not in ids  # `adult: true`
    assert 9108 not in ids  # an unexpected adult flag fails closed
    assert ids == [9101, 9103, 9107]  # everything else is kept


def test_req_5_10_and_8_10_a_page_of_only_adult_items_gives_an_empty_list() -> None:
    """taste-profile-and-recommendations 5.10, 8.10: an empty list, not an error"""
    page = {"results": [{"adult": True, "id": 9102, "title": "Synthetic Fixture Adult"}]}
    provider, _ = serving(page)
    assert provider.popular() == []


@pytest.mark.parametrize("name", ["search_movies", "discover_by_genres"])
def test_req_5_10_and_8_10_include_adult_false_is_sent_where_tmdb_accepts_it(name: str) -> None:
    """taste-profile-and-recommendations 5.10, 8.10; movie-night-rooms 3.15;
    group-recommendations-and-voting 2.12 (D-40)
    """
    provider, recorder = serving({"results": []})
    CALLS[name](provider)
    assert recorder.requests[0].url.params["include_adult"] == "false"


def test_d71_get_movie_returns_a_known_movie_even_if_tmdb_marks_it_adult() -> None:
    """D-71 (Proposed): documents current behavior. It verifies no requirement.

    The approved contract filters only the five list methods. `Movie` has no adult field, and
    None means "unknown ID". A direct lookup can therefore bypass the list filters, so a team
    decision is needed, and a future candidate pool must not add Movies by ID without it.
    """
    details = {**fixture("movie_details.json"), "adult": True}
    provider, _ = serving(details)
    movie = provider.get_movie(MOVIE_ID)
    assert movie is not None
    assert movie.id == MOVIE_ID


# --- Requests: language, authentication, mapping (11.3, 11.7) ---


@pytest.mark.parametrize("name", list(CALLS))
def test_req_11_7_every_request_asks_for_en_us(name: str) -> None:
    """taste-profile-and-recommendations 11.7"""
    provider, recorder = serving(GENERIC_BODY)
    CALLS[name](provider)
    assert len(recorder.requests) == 1
    assert recorder.requests[0].url.params["language"] == "en-US"


@pytest.mark.parametrize("name", list(CALLS))
def test_req_11_3_token_is_sent_as_bearer_header_and_never_in_the_url(name: str) -> None:
    """taste-profile-and-recommendations 11.3 (adapter side: the token leaves the backend only
    in the Authorization header to the provider)
    """
    provider, recorder = serving(GENERIC_BODY)
    CALLS[name](provider)
    request = recorder.requests[0]
    assert request.headers["Authorization"] == f"Bearer {TOKEN}"
    assert request.headers["Accept"] == "application/json"
    assert TOKEN not in str(request.url)
    assert request.url.host == "api.themoviedb.org"
    assert request.url.scheme == "https"


def test_req_11_3_token_appears_in_no_repr_error_or_log(caplog: pytest.LogCaptureFixture) -> None:
    """taste-profile-and-recommendations 11.3 (adapter side: logs and errors stay secret-free)"""
    caplog.set_level(logging.DEBUG)
    statuses = iter([500, 500, 500, 429, 401])
    provider, _ = make(lambda _r: httpx.Response(next(statuses), text=f"echo {TOKEN}"))
    errors = []
    for _ in range(3):
        with pytest.raises(ProviderUnavailable) as caught:
            provider.popular()
        errors.append(caught.value)
    assert TOKEN not in repr(provider)
    for error in errors:
        assert TOKEN not in str(error)
        assert TOKEN not in repr(error)
        assert error.__cause__ is None  # no chained httpx error that could carry the request
    assert TOKEN not in caplog.text
    assert "popular" not in caplog.text  # no URLs or search text in logs


def test_a_token_is_required() -> None:
    """movie-data-api.md rule 4: the provider is built with the server-side token"""
    with pytest.raises(ValueError, match="token"):
        TmdbProvider("  ")


@pytest.mark.parametrize("name", list(CALLS))
def test_calls_use_the_documented_tmdb_paths(name: str) -> None:
    """movie-data-api.md, TMDB mapping (checked against TMDB's reference on 2 Jan 2027)"""
    provider, recorder = serving(GENERIC_BODY)
    CALLS[name](provider)
    request = recorder.requests[0]
    assert request.method == "GET"
    assert request.url.path == PATHS[name]


def test_search_sends_query_and_page() -> None:
    """movie-data-api.md, TMDB mapping"""
    provider, recorder = serving({"results": []})
    provider.search_movies("synthetic title", 4)
    params = recorder.requests[0].url.params
    assert params["query"] == "synthetic title"
    assert params["page"] == "4"


def test_popular_sends_the_page() -> None:
    """movie-data-api.md, TMDB mapping"""
    provider, recorder = serving({"results": []})
    provider.popular(3)
    assert recorder.requests[0].url.params["page"] == "3"


@pytest.mark.parametrize("name", ["recommendations", "similar"])
def test_recommendations_and_similar_request_page_one(name: str) -> None:
    """movie-data-api.md, TMDB mapping: page 1 only"""
    provider, recorder = serving({"results": []})
    CALLS[name](provider)
    assert recorder.requests[0].url.params["page"] == "1"


def test_discover_sends_any_of_the_genres_sorted_by_popularity() -> None:
    """movie-data-api.md, TMDB mapping: `with_genres=a|b` means any of the genres"""
    provider, recorder = serving({"results": []})
    provider.discover_by_genres([3, 1, 3, 2], 2)
    params = recorder.requests[0].url.params
    assert params["with_genres"] == "1|2|3"
    assert params["sort_by"] == "popularity.desc"
    assert params["page"] == "2"


def test_blank_search_and_empty_genre_list_make_no_request() -> None:
    """movie-data-api.md, TMDB mapping: an empty discover filter would match every Movie"""
    provider, recorder = serving({"results": [{"id": 1, "title": "t"}]})
    assert provider.search_movies("   ") == []
    assert provider.discover_by_genres([]) == []
    assert recorder.requests == []


@pytest.mark.parametrize("name", ["search_movies", "popular", "discover_by_genres"])
def test_page_numbers_start_at_one(name: str) -> None:
    """movie-data-api.md, Adapter interface: `page` defaults to 1"""
    provider, recorder = serving({"results": []})
    calls = {
        "search_movies": lambda: provider.search_movies("synthetic", 0),
        "popular": lambda: provider.popular(0),
        "discover_by_genres": lambda: provider.discover_by_genres([1], 0),
    }
    with pytest.raises(ValueError, match="page"):
        calls[name]()
    assert recorder.requests == []
