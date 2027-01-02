"""Movie Data Provider interface and MovieMatch's own movie types (`movie-data-api.md`).

Ranking and services use only these types, never a provider's field names (rule 1, rule 2).
"""

from dataclasses import dataclass
from typing import Protocol

# `movie-data-api.md`, Adapter interface: posters are built from this base and the poster path.
# TMDB documents a /configuration call for it; the constant is a known simplification.
POSTER_BASE_URL = "https://image.tmdb.org/t/p/w342"


class ProviderUnavailable(Exception):
    """The provider failed after the timeout and retry limits, answered HTTP 429, or sent an
    unreadable response. Services map it to 503 PROVIDER_UNAVAILABLE
    (taste-profile-and-recommendations 10.2).

    The message is fixed text: it never carries request data, URLs or credentials.
    """


@dataclass(frozen=True)
class Movie:
    """A Movie as MovieMatch sees it. The ID is the provider's integer ID (D-34)."""

    id: int
    title: str
    year: int | None
    poster_path: str | None
    genre_ids: frozenset[int]


@dataclass(frozen=True)
class Genre:
    id: int
    name: str


class MovieDataProvider(Protocol):
    """The seven calls MovieMatch needs. Every method may raise `ProviderUnavailable`."""

    def search_movies(self, query: str, page: int = 1) -> list[Movie]: ...

    def get_movie(self, movie_id: int) -> Movie | None:
        """None means the provider does not know the ID."""
        ...

    def list_genres(self) -> list[Genre]: ...

    def popular(self, page: int = 1) -> list[Movie]: ...

    def recommendations(self, movie_id: int) -> list[Movie]: ...

    def similar(self, movie_id: int) -> list[Movie]: ...

    def discover_by_genres(self, genre_ids: list[int], page: int = 1) -> list[Movie]:
        """Movies that have any of the genres."""
        ...


def poster_url(poster_path: str | None) -> str | None:
    """The full poster URL, or None for a Movie without a poster."""
    if poster_path is None:
        return None
    return f"{POSTER_BASE_URL}{poster_path}"
