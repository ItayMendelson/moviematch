"""Test helpers for code that uses a Movie Data Provider. Synthetic data only (D-39)."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from app.providers.base import Genre, Movie, MovieDataProvider, ProviderUnavailable
from app.providers.fake import FakeProvider

TMDB_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "tmdb"


def load_tmdb_fixture(name: str) -> Any:
    return json.loads((TMDB_FIXTURES / name).read_text(encoding="utf-8"))


class CountingProvider:
    """Wraps another provider. It counts calls, can fail on demand and can run a hook per call."""

    def __init__(self, inner: MovieDataProvider | None = None) -> None:
        self.inner: MovieDataProvider = inner if inner is not None else FakeProvider()
        self.calls: list[str] = []
        self.fail = False
        self.on_call: Callable[[], None] | None = None

    def count(self, name: str | None = None) -> int:
        return len(self.calls) if name is None else self.calls.count(name)

    def _enter(self, name: str) -> None:
        self.calls.append(name)
        if self.on_call is not None:
            self.on_call()
        if self.fail:
            raise ProviderUnavailable("synthetic outage")

    def search_movies(self, query: str, page: int = 1) -> list[Movie]:
        self._enter("search_movies")
        return self.inner.search_movies(query, page)

    def get_movie(self, movie_id: int) -> Movie | None:
        self._enter("get_movie")
        return self.inner.get_movie(movie_id)

    def list_genres(self) -> list[Genre]:
        self._enter("list_genres")
        return self.inner.list_genres()

    def popular(self, page: int = 1) -> list[Movie]:
        self._enter("popular")
        return self.inner.popular(page)

    def recommendations(self, movie_id: int) -> list[Movie]:
        self._enter("recommendations")
        return self.inner.recommendations(movie_id)

    def similar(self, movie_id: int) -> list[Movie]:
        self._enter("similar")
        return self.inner.similar(movie_id)

    def discover_by_genres(self, genre_ids: list[int], page: int = 1) -> list[Movie]:
        self._enter("discover_by_genres")
        return self.inner.discover_by_genres(genre_ids, page)
