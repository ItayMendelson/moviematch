"""MovieCatalog: caching layer over the Movie Data Provider (`movie-data-api.md`, Caching; D-28).

It is the only caller of the provider. Services get MovieMatch `Movie` and `Genre` types.

Caching rules (all inside TMDB's 6-month limit, API Terms section 1.C):

| Data                                  | Table            | Fresh for | Deleted after |
| ------------------------------------- | ---------------- | --------- | ------------- |
| Lists (popular, recommendations, ...) | `provider_cache` | 24 hours  | 24 hours      |
| Movie details                         | `movies`         | 30 days   | 150 days      |
| Genre list                            | `genres`         | 24 hours  | 150 days      |

Data is fresh while its age is below the limit, so at exactly the limit it is stale. A list result
also upserts its Movies into `movies`, so ranking needs no detail calls.

Locks: the provider is never called while a database transaction is open. Each step reads or
writes in its own short session, so no SQLite write lock is held during a network call. Callers
must do the same: call the catalog before they open `write_transaction`, not inside it.

Adult content (D-40, BR-21): the adapter drops adult items from every list. `get_movie` is a
direct lookup by ID and stores its Movie only in `movies`. A looked-up Movie is never added to a
cached list, so a lookup cannot put an adult title into search or recommendation results. Whether
direct lookups of adult titles should be refused is an open question (D-71).

Cleanup: `purge_expired` is the catalog's part of the shared cleanup loop (`structure.md`,
`services/cleanup`, every [10] minutes). The loop itself belongs to the Room expiry work
(`movie-night-rooms` 5.1) and only has to call it.
"""

import hashlib
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, cast

from sqlalchemy import CursorResult, Delete, delete, select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session, sessionmaker

from app.core.clock import Clock
from app.core.db import write_transaction
from app.core.errors import AppError
from app.models import ProviderCacheEntry, StoredGenre, StoredMovie
from app.providers.base import Genre, Movie, MovieDataProvider, ProviderUnavailable

LIST_TTL = timedelta(hours=24)  # [24] h, D-28
DETAILS_TTL = timedelta(days=30)  # [30] days, D-28
GENRES_TTL = timedelta(hours=24)  # [24] h, D-28
DETAILS_RETENTION = timedelta(days=150)  # [150] days since fetch, D-28
GENRES_RETENTION = timedelta(days=150)  # [150] days, D-28
LIST_RETENTION = LIST_TTL  # lists are deleted when they are no longer fresh

_UNAVAILABLE_MESSAGE = "The movie data provider is unavailable."


class MovieNotFound(AppError):
    """The provider does not know the Movie ID (404 MOVIE_NOT_FOUND).

    taste-profile-and-recommendations 6.8, movie-night-rooms 3.8.
    """

    def __init__(self) -> None:
        super().__init__(404, "MOVIE_NOT_FOUND", "That Movie could not be found.")


@dataclass(frozen=True)
class PurgeResult:
    lists: int
    movies: int
    genres: int


class MovieCatalog:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        provider: MovieDataProvider,
        clock: Clock,
    ) -> None:
        self._session_factory = session_factory
        self._provider = provider
        self._clock = clock

    # --- Movie details ---

    def get_movie(self, movie_id: int, *, bypass_cache: bool = False) -> Movie | None:
        """Details of one Movie. None means the provider answered HTTP 404 for this ID.

        A stored row younger than [30] days is used without a provider call. Otherwise the
        provider is asked and the row is replaced. If that request fails, `ProviderUnavailable`
        is raised and no stale details are returned (taste-profile-and-recommendations 10.2).
        With `bypass_cache` the provider is always asked (`movie-night-rooms` 3.8, D-42).

        A provider 404 deletes the stored row of that Movie, so later calls cannot return
        obsolete details. Ratings and other user data refer to the ID only and are not touched.
        """
        if not bypass_cache:
            stored = self._read_movie(movie_id)
            if stored is not None and self._clock.now() - stored[1] < DETAILS_TTL:
                return stored[0]
        movie = self._provider.get_movie(movie_id)
        if movie is None:
            self._delete_movie(movie_id)
            return None  # nothing is stored for an unknown ID (taste 6.8)
        self._store_movie(movie)
        return movie

    def ensure_movie(self, movie_id: int, *, bypass_cache: bool = False) -> Movie:
        """Like `get_movie`, but an unknown ID raises `MovieNotFound`."""
        movie = self.get_movie(movie_id, bypass_cache=bypass_cache)
        if movie is None:
            raise MovieNotFound
        return movie

    # --- Lists ---

    def search_movies(self, query: str, page: int = 1) -> list[Movie]:
        """Title search. A blank query matches nothing and makes no provider call."""
        normalized = " ".join(query.split())
        if not normalized:
            return []
        digest = hashlib.sha256(normalized.casefold().encode()).hexdigest()  # no text in the key
        return self._cached_list(
            f"search:{digest}:{page}", lambda: self._provider.search_movies(normalized, page)
        )

    def popular(self, page: int = 1) -> list[Movie]:
        return self._cached_list(f"popular:{page}", lambda: self._provider.popular(page))

    def recommendations(self, movie_id: int) -> list[Movie]:
        return self._cached_list(
            f"recommendations:{movie_id}", lambda: self._provider.recommendations(movie_id)
        )

    def similar(self, movie_id: int) -> list[Movie]:
        return self._cached_list(f"similar:{movie_id}", lambda: self._provider.similar(movie_id))

    def discover_by_genres(self, genre_ids: Sequence[int], page: int = 1) -> list[Movie]:
        wanted = sorted(set(genre_ids))
        if not wanted:
            return []
        key = "discover:" + ",".join(str(g) for g in wanted) + f":{page}"
        return self._cached_list(key, lambda: self._provider.discover_by_genres(wanted, page))

    # --- Genres ---

    def list_genres(self) -> list[Genre]:
        """The genre list, served from the database while it is fresh ([24] h).

        When it is stale or missing, the provider is asked and the stored list is replaced. If
        that fails, `ProviderUnavailable` is raised and the stored list stays for
        `stored_genres` (`movie-night-rooms` 6.1, 6.3).
        """
        now = self._clock.now()
        with self._session_factory() as db:
            rows = list(db.execute(select(StoredGenre)).scalars())
        if rows and now - min(r.fetched_at for r in rows) < GENRES_TTL:
            return _sorted_genres(Genre(r.id, r.name) for r in rows)
        genres = _unique_genres(self._provider.list_genres())
        if not genres:
            # An empty list would replace the last good one, and it is no usable answer.
            raise ProviderUnavailable(_UNAVAILABLE_MESSAGE)
        self._replace_genres(genres)
        return _sorted_genres(genres)

    def stored_genres(self) -> list[Genre]:
        """The last successfully loaded genre list, however old, until it is purged ([150] days).

        Never calls the provider. `movie-night-rooms` 6.3 validates a Preferred Genre against it.
        """
        oldest = self._clock.now() - GENRES_RETENTION
        with self._session_factory() as db:
            rows = db.execute(select(StoredGenre).where(StoredGenre.fetched_at > oldest)).scalars()
            return _sorted_genres(Genre(r.id, r.name) for r in rows)

    # --- Cleanup ---

    def purge_expired(self) -> PurgeResult:
        """Delete lists older than [24] h, and Movies and genres older than [150] days."""
        now = self._clock.now()
        with self._session_factory() as db, write_transaction(db):
            lists = _delete_count(
                db,
                delete(ProviderCacheEntry).where(
                    ProviderCacheEntry.fetched_at <= now - LIST_RETENTION
                ),
            )
            movies = _delete_count(
                db, delete(StoredMovie).where(StoredMovie.fetched_at <= now - DETAILS_RETENTION)
            )
            genres = _delete_count(
                db, delete(StoredGenre).where(StoredGenre.fetched_at <= now - GENRES_RETENTION)
            )
        return PurgeResult(lists=lists, movies=movies, genres=genres)

    # --- Internals ---

    def _cached_list(self, key: str, fetch: Callable[[], list[Movie]]) -> list[Movie]:
        cached = self._read_list(key)
        if cached is not None:
            return cached
        movies = _unique_movies(fetch())  # no transaction is open during this call
        self._store_list(key, movies)
        return movies

    def _read_list(self, key: str) -> list[Movie] | None:
        now = self._clock.now()
        with self._session_factory() as db:
            entry = db.get(ProviderCacheEntry, key)
            if entry is None or now - entry.fetched_at >= LIST_TTL:
                return None
            rows = db.execute(select(StoredMovie).where(StoredMovie.id.in_(entry.movie_ids)))
            by_id = {row.id: row for row in rows.scalars()}
            if any(movie_id not in by_id for movie_id in entry.movie_ids):
                return None  # a Movie row is gone, so fetch the list again
            return [_to_movie(by_id[movie_id]) for movie_id in entry.movie_ids]

    def _store_list(self, key: str, movies: list[Movie]) -> None:
        now = self._clock.now()
        with self._session_factory() as db, write_transaction(db):
            _upsert_movies(db, movies, now)
            entry = insert(ProviderCacheEntry).values(
                key=key, movie_ids=[m.id for m in movies], fetched_at=now
            )
            db.execute(
                entry.on_conflict_do_update(
                    index_elements=["key"],
                    set_={"movie_ids": entry.excluded.movie_ids, "fetched_at": now},
                )
            )

    def _read_movie(self, movie_id: int) -> tuple[Movie, datetime] | None:
        with self._session_factory() as db:
            row = db.get(StoredMovie, movie_id)
            return None if row is None else (_to_movie(row), row.fetched_at)

    def _delete_movie(self, movie_id: int) -> None:
        with self._session_factory() as db, write_transaction(db):
            db.execute(delete(StoredMovie).where(StoredMovie.id == movie_id))

    def _store_movie(self, movie: Movie) -> None:
        now = self._clock.now()
        with self._session_factory() as db, write_transaction(db):
            _upsert_movies(db, [movie], now)

    def _replace_genres(self, genres: list[Genre]) -> None:
        now = self._clock.now()
        with self._session_factory() as db, write_transaction(db):
            statement = insert(StoredGenre).values(
                [{"id": g.id, "name": g.name, "fetched_at": now} for g in genres]
            )
            db.execute(
                statement.on_conflict_do_update(
                    index_elements=["id"],
                    set_={"name": statement.excluded.name, "fetched_at": now},
                )
            )
            db.execute(delete(StoredGenre).where(StoredGenre.id.not_in([g.id for g in genres])))


def _delete_count(db: Session, statement: Delete) -> int:
    return cast("CursorResult[Any]", db.execute(statement)).rowcount


def _upsert_movies(db: Session, movies: Sequence[Movie], now: datetime) -> None:
    if not movies:
        return
    statement = insert(StoredMovie).values(
        [
            {
                "id": m.id,
                "title": m.title,
                "year": m.year,
                "poster_path": m.poster_path,
                "genre_ids": sorted(m.genre_ids),
                "fetched_at": now,
            }
            for m in movies
        ]
    )
    excluded = statement.excluded
    db.execute(
        statement.on_conflict_do_update(
            index_elements=["id"],
            set_={
                "title": excluded.title,
                "year": excluded.year,
                "poster_path": excluded.poster_path,
                "genre_ids": excluded.genre_ids,
                "fetched_at": now,
            },
        )
    )


def _to_movie(row: StoredMovie) -> Movie:
    return Movie(row.id, row.title, row.year, row.poster_path, frozenset(row.genre_ids))


def _unique_movies(movies: Iterable[Movie]) -> list[Movie]:
    """Drop repeated IDs, keeping the first one, so the provider's order is kept."""
    seen: dict[int, Movie] = {}
    for movie in movies:
        seen.setdefault(movie.id, movie)
    return list(seen.values())


def _unique_genres(genres: Iterable[Genre]) -> list[Genre]:
    seen: dict[int, Genre] = {}
    for genre in genres:
        seen.setdefault(genre.id, genre)
    return list(seen.values())


def _sorted_genres(genres: Iterable[Genre]) -> list[Genre]:
    """One stable order for fresh and stored lists: by name, then ID (D-72)."""
    return sorted(genres, key=lambda g: (g.name.casefold(), g.id))
