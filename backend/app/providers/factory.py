"""Chooses the Movie Data Provider from the settings (D-72).

Nothing here makes a network request. `fake` never builds a TMDB client, so an offline demo cannot
reach TMDB even if `MOVIE_API_TOKEN` is set. With `tmdb` and no token, calls fail with
`ProviderUnavailable` (HTTP 503) instead of reaching the network.
"""

import logging

from app.core.config import Settings
from app.providers.base import Genre, Movie, MovieDataProvider, ProviderUnavailable
from app.providers.fake import FakeProvider
from app.providers.tmdb import TmdbProvider

logger = logging.getLogger(__name__)


class UnconfiguredProvider:
    """Stands in when `MOVIE_PROVIDER=tmdb` has no `MOVIE_API_TOKEN`. Every call fails visibly."""

    def _fail(self) -> ProviderUnavailable:
        return ProviderUnavailable("The movie data provider is not configured.")

    def search_movies(self, query: str, page: int = 1) -> list[Movie]:
        raise self._fail()

    def get_movie(self, movie_id: int) -> Movie | None:
        raise self._fail()

    def list_genres(self) -> list[Genre]:
        raise self._fail()

    def popular(self, page: int = 1) -> list[Movie]:
        raise self._fail()

    def recommendations(self, movie_id: int) -> list[Movie]:
        raise self._fail()

    def similar(self, movie_id: int) -> list[Movie]:
        raise self._fail()

    def discover_by_genres(self, genre_ids: list[int], page: int = 1) -> list[Movie]:
        raise self._fail()


def provider_from_settings(settings: Settings) -> MovieDataProvider:
    if settings.movie_provider == "fake":
        return FakeProvider()
    if settings.movie_api_token is None:
        logger.warning("MOVIE_API_TOKEN is not set, so Movie Data Provider calls will fail.")
        return UnconfiguredProvider()
    return TmdbProvider(settings.movie_api_token)
