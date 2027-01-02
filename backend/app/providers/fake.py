"""FakeProvider: synthetic Movies for automated tests and the offline demo (D-39).

Every title, ID and genre here is invented. No provider data is copied into this file. Some
entries are marked adult, so tests can prove that adult content never leaves a list (D-40).
It follows the same contract as `TmdbProvider`, including the rule that the lists drop adult
entries while `get_movie` answers for any known ID.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from app.providers.base import Genre, Movie, ProviderUnavailable

PAGE_SIZE = 20  # the size of one TMDB list page


@dataclass(frozen=True)
class FakeEntry:
    movie: Movie
    adult: bool = False


def _entry(
    movie_id: int,
    title: str,
    year: int | None,
    genres: Iterable[int],
    *,
    adult: bool = False,
) -> FakeEntry:
    # No poster paths: a poster URL would point at TMDB's image server, and the offline demo must
    # not make requests there. The UI shows its placeholder for a Movie without a poster.
    return FakeEntry(Movie(movie_id, title, year, None, frozenset(genres)), adult)


# Invented genre IDs and generic names. They do not match any provider's list.
DEFAULT_GENRES: tuple[Genre, ...] = (
    Genre(1, "Action"),
    Genre(2, "Comedy"),
    Genre(3, "Drama"),
    Genre(4, "Horror"),
    Genre(5, "Romance"),
    Genre(6, "Science Fiction"),
    Genre(7, "Animation"),
)

# Order is the fake "popularity" order used by `popular` and `discover_by_genres`.
DEFAULT_ENTRIES: tuple[FakeEntry, ...] = (
    _entry(9001, "Synthetic Skyline", 2019, {1, 6}),
    _entry(9002, "Paper Lanterns", 2016, {3, 5}),
    _entry(9003, "The Quiet Robot", 2021, {6, 7}),
    _entry(9004, "Midnight Pancakes", 2012, {2}),
    _entry(9005, "Hollow Harbor", 2008, {4}),
    _entry(9006, "Sample Heist", 2017, {1, 2}),
    _entry(9007, "Invented Summer", None, {3}),
    _entry(9008, "Placeholder Pirates", 2014, {1, 7}),
    _entry(9009, "Letters to Nobody", 2020, {3, 5}),
    _entry(9010, "Lab Rat Lullaby", 2011, {2, 6}),
    _entry(9011, "Fictional Frights", 2005, {4, 2}),
    _entry(9012, "Mock Mountain", 2023, set()),
    # Adult-marked entries, in every kind of list the adapter serves (D-40).
    _entry(9901, "Synthetic Adult One", 2018, {3, 5}, adult=True),
    _entry(9902, "Synthetic Adult Two", 2015, {1, 2}, adult=True),
    _entry(9903, "Synthetic Adult Three", 2022, {6}, adult=True),
)


class FakeProvider:
    """A deterministic in-memory `MovieDataProvider`."""

    def __init__(
        self,
        entries: Sequence[FakeEntry] = DEFAULT_ENTRIES,
        genres: Sequence[Genre] = DEFAULT_GENRES,
    ) -> None:
        self._entries = tuple(entries)
        self._genres = tuple(genres)

    def search_movies(self, query: str, page: int = 1) -> list[Movie]:
        needle = query.strip().casefold()
        if not needle:
            return []
        matches = (m for m in self._listed() if needle in m.title.casefold())
        return _page(matches, page)

    def get_movie(self, movie_id: int) -> Movie | None:
        return next((e.movie for e in self._entries if e.movie.id == movie_id), None)

    def list_genres(self) -> list[Genre]:
        return list(self._genres)

    def popular(self, page: int = 1) -> list[Movie]:
        return _page(self._listed(), page)

    def recommendations(self, movie_id: int) -> list[Movie]:
        source = self._known(movie_id)
        related = (m for m in self._listed() if m.id != movie_id and m.genre_ids & source.genre_ids)
        return _page(related, 1)

    def similar(self, movie_id: int) -> list[Movie]:
        source = self._known(movie_id)
        related = [m for m in self._listed() if m.id != movie_id and m.genre_ids & source.genre_ids]
        related.sort(key=lambda m: (-len(m.genre_ids & source.genre_ids), m.id))
        return _page(related, 1)

    def discover_by_genres(self, genre_ids: list[int], page: int = 1) -> list[Movie]:
        wanted = set(genre_ids)
        return _page((m for m in self._listed() if m.genre_ids & wanted), page)

    def _listed(self) -> list[Movie]:
        """Movies that may appear in a list: adult entries never do (D-40)."""
        return [e.movie for e in self._entries if not e.adult]

    def _known(self, movie_id: int) -> Movie:
        movie = self.get_movie(movie_id)
        if movie is None:
            # TmdbProvider treats HTTP 404 on these calls as a failed call, and so does this.
            raise ProviderUnavailable("The movie data provider is unavailable.")
        return movie


def _page(movies: Iterable[Movie], page: int) -> list[Movie]:
    if page < 1:
        raise ValueError("The page number starts at 1.")
    items = list(movies)
    start = (page - 1) * PAGE_SIZE
    return items[start : start + PAGE_SIZE]
