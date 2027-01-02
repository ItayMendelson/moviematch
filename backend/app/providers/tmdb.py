"""TMDB adapter (D-18). The only module that knows TMDB's endpoints and field names.

Rules applied here (`movie-data-api.md`):
- rule 5: responses are untrusted; items that cannot be used are dropped, never crash the call.
- rule 10: every attempt has a timeout of at most 5 s, and a call is retried at most twice.
- rule 11 (D-40, BR-21): `include_adult=false` is sent wherever TMDB accepts it, and items
  marked adult are dropped from every list.
- The token goes only into the Authorization header. It is never logged or put in an error.
"""

import logging
import re
from collections.abc import Mapping
from typing import Any, TypeGuard

import httpx

from app.providers.base import Genre, Movie, ProviderUnavailable

logger = logging.getLogger(__name__)
# httpx logs every request URL at INFO, and a URL holds the search text. Keep it out of the logs.
logging.getLogger("httpx").setLevel(logging.WARNING)

BASE_URL = "https://api.themoviedb.org/3"
LANGUAGE = "en-US"  # taste-profile-and-recommendations 11.7
TIMEOUT_SECONDS = 5.0  # rule 10, [5]
MAX_RETRIES = 2  # rule 10, [2]: up to 3 attempts in total
_MIN_PAGE = 1
_UNAVAILABLE_MESSAGE = "The movie data provider is unavailable."
_YEAR = re.compile(r"^(\d{4})(?:-|$)")

_Params = dict[str, str | int]


class _NotFound(Exception):
    """HTTP 404 on a call that treats it as "unknown ID". Never leaves this module."""


class TmdbProvider:
    """`MovieDataProvider` backed by the TMDB API, using a synchronous `httpx.Client` (D-59)."""

    def __init__(
        self,
        token: str,
        *,
        base_url: str = BASE_URL,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if not token.strip():
            raise ValueError("A TMDB API token is required.")
        self._client = httpx.Client(
            base_url=base_url,
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            timeout=httpx.Timeout(TIMEOUT_SECONDS),
            transport=transport,
        )

    def __repr__(self) -> str:
        return "TmdbProvider()"

    def close(self) -> None:
        self._client.close()

    def search_movies(self, query: str, page: int = 1) -> list[Movie]:
        _check_page(page)
        if not query.strip():
            return []  # TMDB needs a query; a blank one cannot match anything
        params: _Params = {"query": query, "include_adult": "false", "page": page}
        return _movies_from_list(self._get_json("/search/movie", params))

    def get_movie(self, movie_id: int) -> Movie | None:
        try:
            body = self._get_json(f"/movie/{movie_id}", {}, missing_ok=True)
        except _NotFound:
            return None  # only a real HTTP 404; a 200 with `null` is an unreadable response
        movie = _movie_from_details(body)
        if movie is None or movie.id != movie_id:
            raise ProviderUnavailable(_UNAVAILABLE_MESSAGE)
        return movie

    def list_genres(self) -> list[Genre]:
        body = _as_object(self._get_json("/genre/movie/list", {}))
        genres = _as_list(body.get("genres"))
        return [genre for genre in (_genre_from(item) for item in genres) if genre is not None]

    def popular(self, page: int = 1) -> list[Movie]:
        _check_page(page)
        return _movies_from_list(self._get_json("/movie/popular", {"page": page}))

    def recommendations(self, movie_id: int) -> list[Movie]:
        return _movies_from_list(self._get_json(f"/movie/{movie_id}/recommendations", {"page": 1}))

    def similar(self, movie_id: int) -> list[Movie]:
        return _movies_from_list(self._get_json(f"/movie/{movie_id}/similar", {"page": 1}))

    def discover_by_genres(self, genre_ids: list[int], page: int = 1) -> list[Movie]:
        _check_page(page)
        if not genre_ids:
            return []  # an empty filter would return unfiltered Movies, not "any of no genres"
        params: _Params = {
            "with_genres": "|".join(str(g) for g in sorted(set(genre_ids))),  # "|" means any
            "sort_by": "popularity.desc",
            "include_adult": "false",
            "page": page,
        }
        return _movies_from_list(self._get_json("/discover/movie", params))

    def _get_json(self, path: str, params: _Params, *, missing_ok: bool = False) -> Any:
        """GET with retries. HTTP 404 raises `_NotFound` if `missing_ok`, else it is a failure."""
        response = self._send(path, {**params, "language": LANGUAGE})
        if response.status_code == 404 and missing_ok:
            raise _NotFound
        if response.status_code != 200:
            logger.warning("Movie data provider answered HTTP %s.", response.status_code)
            raise ProviderUnavailable(_UNAVAILABLE_MESSAGE)
        try:
            return response.json()
        except ValueError:
            logger.warning("Movie data provider sent a body that is not JSON.")
            raise ProviderUnavailable(_UNAVAILABLE_MESSAGE) from None

    def _send(self, path: str, params: _Params) -> httpx.Response:
        """Retry only timeouts, connection errors and 5xx. HTTP 429 and other statuses are final."""
        for attempt in range(MAX_RETRIES + 1):
            try:
                response = self._client.get(path, params=params)
            except httpx.TransportError as exc:
                # Log the exception type only: its text can contain the request URL.
                logger.warning("Movie data provider call failed: %s.", type(exc).__name__)
                continue
            if response.status_code < 500:
                return response
            logger.warning(
                "Movie data provider answered HTTP %s (attempt %d).",
                response.status_code,
                attempt + 1,
            )
        raise ProviderUnavailable(_UNAVAILABLE_MESSAGE)


def _check_page(page: int) -> None:
    if page < _MIN_PAGE:
        raise ValueError("The page number starts at 1.")


def _as_object(value: Any) -> Mapping[str, Any]:
    if not isinstance(value, dict):
        raise ProviderUnavailable(_UNAVAILABLE_MESSAGE)
    return value


def _as_list(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise ProviderUnavailable(_UNAVAILABLE_MESSAGE)
    return value


def _movies_from_list(body: Any) -> list[Movie]:
    """Normalize a TMDB list page. Unusable and adult items are dropped (10.4, D-40)."""
    results = _as_list(_as_object(body).get("results"))
    movies = []
    for item in results:
        movie = _movie_from_list_item(item)
        if movie is not None:
            movies.append(movie)
    return movies


def _movie_from_list_item(item: Any) -> Movie | None:
    if not isinstance(item, dict) or _is_adult(item):
        return None
    genre_ids = frozenset(g for g in _as_items(item.get("genre_ids")) if _is_id(g))
    return _build_movie(item, genre_ids)


def _movie_from_details(item: Any) -> Movie | None:
    """Details carry `genres` as objects, where list items carry `genre_ids`."""
    if not isinstance(item, dict):
        return None
    genres = (_genre_from(g) for g in _as_items(item.get("genres")))
    return _build_movie(item, frozenset(g.id for g in genres if g is not None))


def _build_movie(item: Mapping[str, Any], genre_ids: frozenset[int]) -> Movie | None:
    """A Movie needs an ID and a title (10.4). Year, poster and genres may be missing."""
    movie_id, title = item.get("id"), item.get("title")
    if not _is_id(movie_id) or not isinstance(title, str) or not title.strip():
        return None
    return Movie(
        id=movie_id,
        title=title,
        year=_year_from(item.get("release_date")),
        poster_path=_poster_path_from(item.get("poster_path")),
        genre_ids=genre_ids,
    )


def _genre_from(item: Any) -> Genre | None:
    if not isinstance(item, dict):
        return None
    genre_id, name = item.get("id"), item.get("name")
    if not _is_id(genre_id) or not isinstance(name, str) or not name.strip():
        return None
    return Genre(id=genre_id, name=name)


def _is_adult(item: Mapping[str, Any]) -> bool:
    """Only a missing flag or the boolean `false` is not adult. Everything else fails closed.

    Identity checks on purpose: `0 == False` in Python, so `0` must not pass as `false`.
    """
    if "adult" not in item:
        return False
    return item["adult"] is not False


def _is_id(value: Any) -> TypeGuard[int]:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _as_items(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _year_from(value: Any) -> int | None:
    match = _YEAR.match(value) if isinstance(value, str) else None
    return int(match.group(1)) if match else None


def _poster_path_from(value: Any) -> str | None:
    return value if isinstance(value, str) and value.startswith("/") else None
