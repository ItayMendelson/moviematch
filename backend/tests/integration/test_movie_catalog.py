"""MovieCatalog: cache rules of D-28 against a temporary database and a counting fake provider.

Service level only. The endpoints are tested in test_movies_api.py. The Rating, Room and
recommendation features that use the catalog come with later tasks, and test their own behavior.
"""

from datetime import timedelta

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.db import write_transaction
from app.models import ProviderCacheEntry, StoredGenre, StoredMovie, User
from app.providers.base import Genre, Movie, ProviderUnavailable
from app.providers.fake import DEFAULT_ENTRIES, FakeEntry, FakeProvider
from app.services.movie_catalog import (
    DETAILS_RETENTION,
    DETAILS_TTL,
    GENRES_RETENTION,
    GENRES_TTL,
    LIST_TTL,
    MovieCatalog,
    MovieNotFound,
    PurgeResult,
)
from tests.conftest import START, FixedClock
from tests.providers_support import CountingProvider

ONE_SECOND = timedelta(seconds=1)
POPULAR_IDS = [e.movie.id for e in DEFAULT_ENTRIES if not e.adult]
ADULT_ID = next(e.movie.id for e in DEFAULT_ENTRIES if e.adult)
KNOWN_ID = 9001
FAKE_HASH = "not-a-real-hash"
GENRE_COUNT = len(FakeProvider().list_genres())


@pytest.fixture
def provider() -> CountingProvider:
    return CountingProvider()


@pytest.fixture
def catalog(
    session_factory: sessionmaker[Session], provider: CountingProvider, clock: FixedClock
) -> MovieCatalog:
    return MovieCatalog(session_factory, provider, clock)


def _rows[T](session_factory: sessionmaker[Session], model: type[T]) -> list[T]:
    with session_factory() as db:
        return list(db.execute(select(model)).scalars())


def _cache_entry(session_factory: sessionmaker[Session], key: str) -> ProviderCacheEntry | None:
    with session_factory() as db:
        return db.get(ProviderCacheEntry, key)


# --- Lists: hits, misses, expiry (D-28) ---


def test_a_list_is_fetched_once_and_then_served_from_the_database(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """movie-data-api.md, Caching: lists are fresh for 24 hours (D-28)"""
    first = catalog.popular()
    second = catalog.popular()
    assert first == second
    assert [m.id for m in first] == POPULAR_IDS
    assert provider.count("popular") == 1


def test_a_list_is_fresh_until_24_hours_and_stale_at_exactly_24_hours(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """movie-data-api.md, Caching (D-28): fresh while its age is below 24 hours"""
    catalog.popular()
    clock.advance(LIST_TTL - ONE_SECOND)
    catalog.popular()
    assert provider.count("popular") == 1  # 23 h 59 min 59 s: still fresh
    clock.advance(ONE_SECOND)
    catalog.popular()
    assert provider.count("popular") == 2  # exactly 24 h: fetched again


def test_a_refreshed_list_gets_a_new_fetch_time(
    catalog: MovieCatalog, session_factory: sessionmaker[Session], clock: FixedClock
) -> None:
    """movie-data-api.md, Caching (D-28)"""
    catalog.popular()
    clock.advance(LIST_TTL)
    catalog.popular()
    entry = _cache_entry(session_factory, "popular:1")
    assert entry is not None
    assert entry.fetched_at == START + LIST_TTL


def test_lists_of_different_kinds_and_parameters_are_cached_separately(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """movie-data-api.md, Caching: the key is the method and its parameters"""
    catalog.popular(1)
    catalog.popular(2)
    catalog.recommendations(KNOWN_ID)
    catalog.similar(KNOWN_ID)
    catalog.discover_by_genres([2, 1])
    catalog.discover_by_genres([1, 2, 2])  # same genres in another order: same list
    catalog.search_movies("Synthetic")
    assert provider.calls == [
        "popular",
        "popular",
        "recommendations",
        "similar",
        "discover_by_genres",
        "search_movies",
    ]
    catalog.popular(2)
    catalog.recommendations(KNOWN_ID)
    catalog.similar(KNOWN_ID)
    assert provider.count() == 6  # all three served from the database


def test_search_ignores_case_and_spacing_and_stores_no_query_text(
    catalog: MovieCatalog,
    provider: CountingProvider,
    session_factory: sessionmaker[Session],
) -> None:
    """movie-data-api.md, Caching; security-privacy.md: no free text is kept in the cache keys"""
    first = catalog.search_movies("Synthetic  Skyline")
    assert catalog.search_movies("  synthetic skyline ") == first
    assert provider.count("search_movies") == 1
    assert [m.id for m in first] == [9001]
    keys = [e.key for e in _rows(session_factory, ProviderCacheEntry)]
    assert keys and all("skyline" not in key.lower() for key in keys)


def test_a_blank_search_and_an_empty_genre_filter_make_no_provider_call(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """movie-data-api.md rule 7: no call for a request that cannot match anything"""
    assert catalog.search_movies("   ") == []
    assert catalog.discover_by_genres([]) == []
    assert provider.count() == 0


def test_an_empty_provider_answer_is_cached_as_a_valid_result(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """movie-data-api.md, Caching: an empty list from a working provider is an answer"""
    assert catalog.search_movies("no such title") == []
    assert catalog.search_movies("no such title") == []
    assert provider.count("search_movies") == 1


# --- Lists: database upserts and order ---


def test_provider_order_is_kept_and_not_sorted_by_id(
    session_factory: sessionmaker[Session], clock: FixedClock
) -> None:
    """taste-profile-and-recommendations design 3.3: the order of a list is the provider's"""
    reversed_entries = list(reversed(DEFAULT_ENTRIES))
    catalog = MovieCatalog(session_factory, CountingProvider(FakeProvider(reversed_entries)), clock)
    fresh = catalog.popular()
    assert [m.id for m in fresh] == sorted(POPULAR_IDS, reverse=True)
    cached = catalog.popular()  # read back from the database
    assert cached == fresh
    entry = _cache_entry(session_factory, "popular:1")
    assert entry is not None
    assert entry.movie_ids == [m.id for m in fresh]


def test_a_list_upserts_every_movie_with_its_details(
    catalog: MovieCatalog, session_factory: sessionmaker[Session], clock: FixedClock
) -> None:
    """movie-data-api.md, Caching: every list result also upserts its Movies"""
    movies = catalog.popular()
    rows = {row.id: row for row in _rows(session_factory, StoredMovie)}
    assert set(rows) == set(POPULAR_IDS)
    for movie in movies:
        row = rows[movie.id]
        assert (row.title, row.year, row.poster_path) == (
            movie.title,
            movie.year,
            movie.poster_path,
        )
        assert frozenset(row.genre_ids) == movie.genre_ids
        assert row.fetched_at == clock.now()


def test_a_second_list_with_the_same_movie_updates_its_row_instead_of_duplicating_it(
    session_factory: sessionmaker[Session], clock: FixedClock
) -> None:
    """movie-data-api.md, Caching: upsert by Movie ID"""
    provider = CountingProvider(
        FakeProvider([FakeEntry(Movie(1, "Old Title", 2000, None, frozenset({1})))])
    )
    catalog = MovieCatalog(session_factory, provider, clock)
    catalog.popular()
    clock.advance(LIST_TTL)
    provider.inner = FakeProvider(
        [FakeEntry(Movie(1, "New Title", 2001, "/p.jpg", frozenset({2})))]
    )
    catalog.popular()
    (row,) = _rows(session_factory, StoredMovie)
    assert (row.title, row.year, row.poster_path, row.genre_ids) == (
        "New Title",
        2001,
        "/p.jpg",
        [2],
    )
    assert row.fetched_at == clock.now()


def test_repeated_ids_in_one_provider_list_are_kept_once_in_first_position(
    session_factory: sessionmaker[Session], clock: FixedClock
) -> None:
    """movie-data-api.md, Caching: upsert by ID, list in provider order"""
    a = Movie(1, "A", None, None, frozenset())
    b = Movie(2, "B", None, None, frozenset())
    provider = CountingProvider(FakeProvider([FakeEntry(x) for x in (a, b, a, b)]))
    catalog = MovieCatalog(session_factory, provider, clock)
    assert [m.id for m in catalog.popular()] == [1, 2]
    assert [m.id for m in catalog.popular()] == [1, 2]
    entry = _cache_entry(session_factory, "popular:1")
    assert entry is not None and entry.movie_ids == [1, 2]


def test_a_cached_list_is_fetched_again_when_one_of_its_movie_rows_is_gone(
    catalog: MovieCatalog, provider: CountingProvider, session_factory: sessionmaker[Session]
) -> None:
    """movie-data-api.md, Caching: a list is never served with missing Movies"""
    catalog.popular()
    with session_factory() as db, write_transaction(db):
        db.delete(db.get(StoredMovie, POPULAR_IDS[3]))
    assert [m.id for m in catalog.popular()] == POPULAR_IDS
    assert provider.count("popular") == 2
    assert len(_rows(session_factory, StoredMovie)) == len(POPULAR_IDS)


# --- Provider failures (10.2) ---


def test_req_10_2_a_failing_list_call_raises_and_stores_nothing(
    catalog: MovieCatalog, provider: CountingProvider, session_factory: sessionmaker[Session]
) -> None:
    """taste-profile-and-recommendations 10.2 (catalog level: the 503 comes from the API)"""
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.popular()
    assert _rows(session_factory, ProviderCacheEntry) == []
    assert _rows(session_factory, StoredMovie) == []


def test_req_10_2_an_outage_never_returns_an_empty_list_and_a_retry_works(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """taste-profile-and-recommendations 10.2"""
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.search_movies("Synthetic")
    provider.fail = False
    assert catalog.search_movies("Synthetic")  # the failure was not cached


def test_req_10_2_a_fresh_cached_list_is_served_during_an_outage(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """taste-profile-and-recommendations 10.2; movie-data-api.md rule 6: keep what still works"""
    expected = catalog.popular()
    provider.fail = True
    assert catalog.popular() == expected


def test_req_10_2_a_stale_list_is_not_served_during_an_outage(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """taste-profile-and-recommendations 10.2: no stale list is presented as a result"""
    catalog.popular()
    clock.advance(LIST_TTL)
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.popular()


# --- Movie details (6.8) ---


def test_movie_details_are_fetched_once_and_stored(
    catalog: MovieCatalog, provider: CountingProvider, session_factory: sessionmaker[Session]
) -> None:
    """movie-data-api.md, Caching: details are kept in `movies`"""
    movie = catalog.get_movie(KNOWN_ID)
    assert movie is not None and movie.id == KNOWN_ID
    assert catalog.get_movie(KNOWN_ID) == movie
    assert provider.count("get_movie") == 1
    assert [r.id for r in _rows(session_factory, StoredMovie)] == [KNOWN_ID]


def test_movie_details_are_fresh_for_30_days_and_refreshed_at_exactly_30_days(
    catalog: MovieCatalog,
    provider: CountingProvider,
    clock: FixedClock,
    session_factory: sessionmaker[Session],
) -> None:
    """movie-data-api.md, Caching (D-28): refreshed after 30 days when next needed"""
    catalog.get_movie(KNOWN_ID)
    clock.advance(DETAILS_TTL - ONE_SECOND)
    catalog.get_movie(KNOWN_ID)
    assert provider.count("get_movie") == 1
    clock.advance(ONE_SECOND)
    catalog.get_movie(KNOWN_ID)
    assert provider.count("get_movie") == 2
    (row,) = _rows(session_factory, StoredMovie)
    assert row.fetched_at == clock.now()  # the 150-day retention starts again


def test_bypass_cache_always_asks_the_provider_and_refreshes_the_row(
    catalog: MovieCatalog,
    provider: CountingProvider,
    clock: FixedClock,
    session_factory: sessionmaker[Session],
) -> None:
    """movie-night-rooms 3.8 (D-42): Inspiration Movies are verified with the cache bypassed"""
    catalog.get_movie(KNOWN_ID)
    clock.advance(timedelta(days=1))
    assert catalog.get_movie(KNOWN_ID, bypass_cache=True) is not None
    assert provider.count("get_movie") == 2
    (row,) = _rows(session_factory, StoredMovie)
    assert row.fetched_at == clock.now()


def test_req_6_8_an_unknown_id_is_none_and_nothing_is_stored(
    catalog: MovieCatalog, provider: CountingProvider, session_factory: sessionmaker[Session]
) -> None:
    """taste-profile-and-recommendations 6.8 (catalog level: the Rating endpoint is task 7.1)"""
    assert catalog.get_movie(1) is None
    assert provider.count("get_movie") == 1
    assert _rows(session_factory, StoredMovie) == []
    assert _rows(session_factory, ProviderCacheEntry) == []


def test_req_6_8_ensure_movie_raises_the_404_movie_not_found_error(
    catalog: MovieCatalog, session_factory: sessionmaker[Session]
) -> None:
    """taste-profile-and-recommendations 6.8; movie-night-rooms 3.8"""
    with pytest.raises(MovieNotFound) as caught:
        catalog.ensure_movie(1)
    assert (caught.value.status, caught.value.code) == (404, "MOVIE_NOT_FOUND")
    assert _rows(session_factory, StoredMovie) == []
    assert catalog.ensure_movie(KNOWN_ID).id == KNOWN_ID


def test_req_6_8_only_a_provider_404_means_unknown_an_outage_is_not_not_found(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """taste-profile-and-recommendations 6.8, 10.2: a failing provider is not "unknown ID" """
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.get_movie(KNOWN_ID)
    with pytest.raises(ProviderUnavailable):
        catalog.ensure_movie(KNOWN_ID)


def test_req_10_2_fresh_details_are_served_during_an_outage_without_a_provider_request(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """taste-profile-and-recommendations 10.2: no provider request is needed, so none fails"""
    stored = catalog.get_movie(KNOWN_ID)
    clock.advance(DETAILS_TTL - ONE_SECOND)
    provider.fail = True
    calls_before = provider.count()
    assert catalog.get_movie(KNOWN_ID) == stored
    assert provider.count() == calls_before


@pytest.mark.parametrize("age", [DETAILS_TTL, timedelta(days=100), DETAILS_RETENTION])
def test_req_10_2_stale_details_are_not_returned_when_the_refresh_fails(
    catalog: MovieCatalog,
    provider: CountingProvider,
    clock: FixedClock,
    session_factory: sessionmaker[Session],
    age: timedelta,
) -> None:
    """taste-profile-and-recommendations 10.2: a necessary provider request that fails gives
    `ProviderUnavailable`, never silently stale details (a rating-history fallback for 12.5 is a
    separate, later method)
    """
    catalog.get_movie(KNOWN_ID)
    clock.advance(age)
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.get_movie(KNOWN_ID)
    with pytest.raises(ProviderUnavailable):
        catalog.ensure_movie(KNOWN_ID)
    assert [r.id for r in _rows(session_factory, StoredMovie)] == [KNOWN_ID]  # kept, not served


def test_a_failed_refresh_does_not_extend_the_life_of_stale_details(
    catalog: MovieCatalog,
    provider: CountingProvider,
    clock: FixedClock,
    session_factory: sessionmaker[Session],
) -> None:
    """movie-data-api.md, Caching (D-28): only a successful fetch renews `fetched_at`"""
    catalog.get_movie(KNOWN_ID)
    fetched_at = clock.now()
    clock.advance(DETAILS_TTL)
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.get_movie(KNOWN_ID)
    (row,) = _rows(session_factory, StoredMovie)
    assert row.fetched_at == fetched_at


def test_bypass_cache_does_not_hide_an_outage_behind_fresh_stored_details(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """movie-night-rooms 6.5"""
    catalog.get_movie(KNOWN_ID)
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.get_movie(KNOWN_ID, bypass_cache=True)


# --- A definitive provider 404 for a cached Movie ---


@pytest.mark.parametrize("bypass_cache", [True, False], ids=["bypass-cache", "stale-refresh"])
def test_req_6_8_a_provider_404_for_a_cached_movie_removes_its_details(
    catalog: MovieCatalog,
    provider: CountingProvider,
    clock: FixedClock,
    session_factory: sessionmaker[Session],
    bypass_cache: bool,
) -> None:
    """taste-profile-and-recommendations 6.8: a Movie the provider no longer knows is unknown

    Later requests must not return the obsolete cached details.
    """
    catalog.get_movie(KNOWN_ID)
    catalog.get_movie(9002)
    clock.advance(DETAILS_TTL)  # stale, so that a normal lookup asks the provider
    provider.inner = FakeProvider([e for e in DEFAULT_ENTRIES if e.movie.id != KNOWN_ID])
    assert catalog.get_movie(KNOWN_ID, bypass_cache=bypass_cache) is None
    assert [r.id for r in _rows(session_factory, StoredMovie)] == [9002]  # only that Movie's row
    calls_before = provider.count("get_movie")
    assert catalog.get_movie(KNOWN_ID) is None  # not the obsolete details
    assert provider.count("get_movie") == calls_before + 1  # it asked again, found no cache
    with pytest.raises(MovieNotFound):
        catalog.ensure_movie(KNOWN_ID)


def test_req_6_8_after_a_bypass_404_a_fresh_cached_row_can_no_longer_be_served(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """taste-profile-and-recommendations 6.8: the row was fresh, and the bypass lookup removed it"""
    assert catalog.get_movie(KNOWN_ID) is not None
    provider.inner = FakeProvider([])
    assert catalog.get_movie(KNOWN_ID, bypass_cache=True) is None
    provider.fail = True  # if the row were still there, this lookup would not need the provider
    with pytest.raises(ProviderUnavailable):
        catalog.get_movie(KNOWN_ID)


def test_req_6_8_a_cached_list_with_a_removed_movie_is_fetched_again(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """taste-profile-and-recommendations 6.8: a list cannot bring the obsolete Movie back"""
    catalog.popular()
    provider.inner = FakeProvider([e for e in DEFAULT_ENTRIES if e.movie.id != KNOWN_ID])
    assert catalog.get_movie(KNOWN_ID, bypass_cache=True) is None
    assert KNOWN_ID not in [m.id for m in catalog.popular()]
    assert provider.count("popular") == 2  # the cached list had to be replaced


def test_a_provider_404_keeps_users_and_sessions_and_the_other_movies(
    catalog: MovieCatalog,
    provider: CountingProvider,
    session_factory: sessionmaker[Session],
) -> None:
    """taste-profile-and-recommendations 6.8: user data is not touched (Ratings use IDs only)"""
    with session_factory() as db, write_transaction(db):
        db.add(
            User(
                email="ada@example.test",
                display_name="Ada",
                password_hash=FAKE_HASH,
                created_at=START,
            )
        )
    catalog.popular()
    provider.inner = FakeProvider([])
    assert catalog.get_movie(KNOWN_ID, bypass_cache=True) is None
    remaining = {r.id for r in _rows(session_factory, StoredMovie)}
    assert remaining == set(POPULAR_IDS) - {KNOWN_ID}
    assert [u.email for u in _rows(session_factory, User)] == ["ada@example.test"]


def test_an_outage_is_not_a_404_and_keeps_the_stored_row(
    catalog: MovieCatalog, provider: CountingProvider, session_factory: sessionmaker[Session]
) -> None:
    """taste-profile-and-recommendations 6.8, 10.2: only a definitive 404 removes details"""
    catalog.get_movie(KNOWN_ID)
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.get_movie(KNOWN_ID, bypass_cache=True)
    assert [r.id for r in _rows(session_factory, StoredMovie)] == [KNOWN_ID]


# --- Adult content and direct lookups (D-40, D-71) ---


def test_a_direct_lookup_is_never_added_to_a_search_or_recommendation_list(
    catalog: MovieCatalog, session_factory: sessionmaker[Session]
) -> None:
    """D-71 (Proposed): a looked-up adult Movie must not enter any cached list

    Adult titles are dropped by the adapter from lists. A lookup by ID returns the known Movie
    as the contract says, and the catalog keeps it only as a `movies` row.
    """
    looked_up = catalog.get_movie(ADULT_ID)
    assert looked_up is not None and looked_up.id == ADULT_ID
    lists = [
        catalog.search_movies("Synthetic"),
        catalog.search_movies("Synthetic Adult"),
        catalog.popular(),
        catalog.recommendations(KNOWN_ID),
        catalog.similar(KNOWN_ID),
        catalog.discover_by_genres([1, 2, 3, 5, 6]),
    ]
    assert all(ADULT_ID not in [m.id for m in movies] for movies in lists)
    for entry in _rows(session_factory, ProviderCacheEntry):
        assert ADULT_ID not in entry.movie_ids


def test_adult_movies_are_in_no_list_the_catalog_serves(catalog: MovieCatalog) -> None:
    """taste-profile-and-recommendations 5.10, 8.10; movie-night-rooms 3.15;
    group-recommendations-and-voting 2.12 (service level, with FakeProvider)
    """
    adult_ids = {e.movie.id for e in DEFAULT_ENTRIES if e.adult}
    lists = [
        catalog.popular(),
        catalog.search_movies("Synthetic"),
        catalog.recommendations(KNOWN_ID),
        catalog.similar(KNOWN_ID),
        catalog.discover_by_genres([1, 2, 3, 5, 6]),
    ]
    for movies in lists:
        assert movies
        assert not adult_ids & {m.id for m in movies}


# --- Genres ---


def test_the_genre_list_is_loaded_once_stored_and_sorted_by_name(
    catalog: MovieCatalog, provider: CountingProvider, session_factory: sessionmaker[Session]
) -> None:
    """movie-night-rooms 6.1: the stored list is served while it is fresh"""
    first = catalog.list_genres()
    assert [g.name for g in first] == sorted(g.name for g in first)
    assert catalog.list_genres() == first
    assert provider.count("list_genres") == 1
    assert {(r.id, r.name) for r in _rows(session_factory, StoredGenre)} == {
        (g.id, g.name) for g in first
    }


def test_the_genre_list_is_fresh_until_24_hours_and_stale_at_exactly_24_hours(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """movie-data-api.md, Caching (D-28)"""
    catalog.list_genres()
    clock.advance(GENRES_TTL - ONE_SECOND)
    catalog.list_genres()
    assert provider.count("list_genres") == 1
    clock.advance(ONE_SECOND)
    catalog.list_genres()
    assert provider.count("list_genres") == 2


def test_a_refreshed_genre_list_replaces_the_old_one(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """movie-data-api.md, Caching: the list is replaced, so a dropped genre is gone"""
    catalog.list_genres()
    clock.advance(GENRES_TTL)
    provider.inner = FakeProvider(genres=[Genre(2, "Comedy Renamed"), Genre(99, "New Genre")])
    assert catalog.list_genres() == [Genre(2, "Comedy Renamed"), Genre(99, "New Genre")]
    assert catalog.stored_genres() == [Genre(2, "Comedy Renamed"), Genre(99, "New Genre")]


def test_req_10_2_and_movie_night_rooms_6_1_a_stale_genre_list_with_an_outage_is_unavailable(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """taste-profile-and-recommendations 10.2; movie-night-rooms 6.1: 503, never an empty list"""
    catalog.list_genres()
    clock.advance(GENRES_TTL)
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.list_genres()


def test_the_last_genre_list_survives_an_outage_for_stored_genres(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """movie-night-rooms 6.3: a Preferred Genre is checked against the last loaded list"""
    loaded = catalog.list_genres()
    clock.advance(timedelta(days=3))
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.list_genres()
    assert catalog.stored_genres() == loaded
    assert provider.count("list_genres") == 2  # `stored_genres` made no call


def test_without_any_loaded_genre_list_an_outage_is_unavailable_and_nothing_is_stored(
    catalog: MovieCatalog, provider: CountingProvider
) -> None:
    """movie-night-rooms design 3.4 step 5: no list ever loaded means 503"""
    provider.fail = True
    with pytest.raises(ProviderUnavailable):
        catalog.list_genres()
    assert catalog.stored_genres() == []


def test_an_empty_provider_genre_list_does_not_replace_the_stored_one(
    catalog: MovieCatalog, provider: CountingProvider, clock: FixedClock
) -> None:
    """D-72: an empty genre list is treated as an unusable answer"""
    loaded = catalog.list_genres()
    clock.advance(GENRES_TTL)
    provider.inner = FakeProvider(genres=[])
    with pytest.raises(ProviderUnavailable):
        catalog.list_genres()
    assert catalog.stored_genres() == loaded


def test_stored_genres_stop_at_the_150_day_retention_limit(
    catalog: MovieCatalog, clock: FixedClock
) -> None:
    """movie-data-api.md, Caching (D-28): genres are kept at most 150 days"""
    loaded = catalog.list_genres()
    clock.advance(GENRES_RETENTION - ONE_SECOND)
    assert catalog.stored_genres() == loaded
    clock.advance(ONE_SECOND)
    assert catalog.stored_genres() == []


# --- Cleanup ---


def test_purge_deletes_lists_at_24_hours_and_keeps_younger_ones(
    catalog: MovieCatalog, clock: FixedClock, session_factory: sessionmaker[Session]
) -> None:
    """movie-data-api.md, Caching (D-28): lists are deleted after 24 hours"""
    catalog.popular()
    clock.advance(LIST_TTL - ONE_SECOND)
    assert catalog.purge_expired().lists == 0
    clock.advance(ONE_SECOND)
    assert catalog.purge_expired().lists == 1
    assert _rows(session_factory, ProviderCacheEntry) == []
    assert len(_rows(session_factory, StoredMovie)) == len(POPULAR_IDS)  # details live longer


def test_purge_deletes_movie_details_and_genres_at_150_days(
    catalog: MovieCatalog, clock: FixedClock, session_factory: sessionmaker[Session]
) -> None:
    """movie-data-api.md, Caching (D-28): details and genres are deleted after 150 days"""
    catalog.get_movie(KNOWN_ID)
    catalog.list_genres()
    clock.advance(DETAILS_RETENTION - ONE_SECOND)
    assert catalog.purge_expired() == PurgeResult(lists=0, movies=0, genres=0)
    clock.advance(ONE_SECOND)
    result = catalog.purge_expired()
    assert (result.movies, result.genres) == (1, GENRE_COUNT)
    assert _rows(session_factory, StoredMovie) == []
    assert _rows(session_factory, StoredGenre) == []


def test_purge_keeps_a_movie_that_was_refreshed(
    catalog: MovieCatalog, clock: FixedClock, session_factory: sessionmaker[Session]
) -> None:
    """movie-data-api.md, Caching (D-28): 150 days count from the latest fetch"""
    catalog.get_movie(KNOWN_ID)
    clock.advance(timedelta(days=100))
    catalog.get_movie(KNOWN_ID, bypass_cache=True)
    clock.advance(timedelta(days=100))  # 200 days since the first fetch, 100 since the last
    assert catalog.purge_expired().movies == 0
    assert len(_rows(session_factory, StoredMovie)) == 1


def test_purge_touches_no_user_data(
    catalog: MovieCatalog, clock: FixedClock, session_factory: sessionmaker[Session]
) -> None:
    """D-28: the cleanup removes cached provider data only"""
    with session_factory() as db, write_transaction(db):
        db.add(
            User(
                email="ada@example.test",
                display_name="Ada",
                password_hash=FAKE_HASH,
                created_at=START,
            )
        )
    catalog.popular()
    catalog.list_genres()
    clock.advance(timedelta(days=200))
    catalog.purge_expired()
    with session_factory() as db:
        assert db.scalar(select(func.count()).select_from(User)) == 1


# --- Locks and the injected clock ---


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.popular(),
        lambda c: c.search_movies("Synthetic"),
        lambda c: c.get_movie(KNOWN_ID),
        lambda c: c.get_movie(KNOWN_ID, bypass_cache=True),
        lambda c: c.list_genres(),
    ],
    ids=["list", "search", "details", "details-bypass", "genres"],
)
def test_no_database_write_lock_is_held_during_a_provider_call(
    call: object,
    session_factory: sessionmaker[Session],
    clock: FixedClock,
) -> None:
    """No requirement number: the rule is in the task text of 3.2 and tech.md principle 6.

    While the provider call runs, another connection takes a write lock with BEGIN IMMEDIATE.
    That would wait for the busy timeout and then fail if the catalog held a lock.
    """
    provider = CountingProvider()
    written: list[int] = []

    def write_elsewhere() -> None:
        with session_factory() as other, write_transaction(other):
            other.add(
                User(
                    email="lock@example.test",
                    display_name="L",
                    password_hash=FAKE_HASH,
                    created_at=START,
                )
            )
        written.append(1)
        with session_factory() as other, write_transaction(other):
            other.execute(User.__table__.delete())

    provider.on_call = write_elsewhere
    catalog = MovieCatalog(session_factory, provider, clock)
    call(catalog)  # type: ignore[operator]
    assert written == [1]


def test_the_catalog_reads_time_only_from_the_injected_clock(
    session_factory: sessionmaker[Session], clock: FixedClock
) -> None:
    """D-28 tests need a deterministic clock: stored times are the injected clock's times"""
    clock.advance(timedelta(days=5))
    catalog = MovieCatalog(session_factory, CountingProvider(), clock)
    catalog.popular()
    entry = _cache_entry(session_factory, "popular:1")
    assert entry is not None and entry.fetched_at == START + timedelta(days=5)
