"""FakeProvider contract (taste task 3.3): synthetic data that behaves like the adapter.

Adapter-level only. Tests of services and endpoints that use `FakeProvider` come with tasks 3.2
and later.
"""

from collections.abc import Callable
from typing import Any

import pytest

from app.providers.base import (
    Genre,
    Movie,
    MovieDataProvider,
    ProviderUnavailable,
    poster_url,
)
from app.providers.fake import (
    DEFAULT_ENTRIES,
    PAGE_SIZE,
    FakeEntry,
    FakeProvider,
)

ADULT_IDS = {e.movie.id for e in DEFAULT_ENTRIES if e.adult}
ADULT_TITLES = {e.movie.title for e in DEFAULT_ENTRIES if e.adult}
SOURCE_ID = 9001  # Action, Science Fiction

# Every list method, called so that the adult entries would match if they were not filtered.
LISTS: dict[str, Callable[[FakeProvider], list[Movie]]] = {
    "search_movies": lambda p: p.search_movies("Synthetic"),
    "popular": lambda p: p.popular(),
    "recommendations": lambda p: p.recommendations(SOURCE_ID),
    "similar": lambda p: p.similar(SOURCE_ID),
    "discover_by_genres": lambda p: p.discover_by_genres([1, 2, 3, 5, 6]),
}


def test_fake_provider_implements_the_interface() -> None:
    """movie-data-api.md, Adapter interface"""
    provider: MovieDataProvider = FakeProvider()
    assert provider.list_genres()


def test_default_catalog_is_synthetic_and_covers_the_edge_cases() -> None:
    """movie-data-api.md rule 9 (D-39): invented data, with adult and incomplete entries"""
    movies = [e.movie for e in DEFAULT_ENTRIES]
    assert ADULT_IDS  # adult examples exist (D-40)
    assert all(isinstance(m.id, int) for m in movies)
    assert len({m.id for m in movies}) == len(movies)
    assert any(m.year is None for m in movies)
    assert any(not m.genre_ids for m in movies)
    known_genres = {g.id for g in FakeProvider().list_genres()}
    assert all(m.genre_ids <= known_genres for m in movies)


def test_default_catalog_has_no_poster_paths() -> None:
    """movie-data-api.md rule 9: a fake poster URL would reach TMDB's image server

    The offline demo must not request images from the provider. The UI placeholder covers
    a Movie without a poster.
    """
    assert all(e.movie.poster_path is None for e in DEFAULT_ENTRIES)
    provider = FakeProvider()
    every_call = [
        *provider.popular(),
        *provider.search_movies("Synthetic"),
        *provider.recommendations(SOURCE_ID),
        *provider.similar(SOURCE_ID),
        *provider.discover_by_genres([1, 2, 3, 4, 5, 6, 7]),
    ]
    assert every_call
    assert all(poster_url(m.poster_path) is None for m in every_call)
    assert all(poster_url(m.poster_path) is None for m in [provider.get_movie(SOURCE_ID)] if m)


@pytest.mark.parametrize("name", list(LISTS))
def test_req_5_10_and_8_10_adult_entries_never_appear_in_a_list(name: str) -> None:
    """taste-profile-and-recommendations 5.10, 8.10;
    movie-night-rooms 3.15 (search); group-recommendations-and-voting 2.12 (pool sources)
    """
    movies = LISTS[name](FakeProvider())
    assert movies  # the list is not empty, so the check below means something
    assert not ADULT_IDS & {m.id for m in movies}
    assert not ADULT_TITLES & {m.title for m in movies}


def test_req_5_10_and_8_10_adult_entries_would_match_without_the_filter() -> None:
    """taste-profile-and-recommendations 5.10, 8.10: guards the test above against a vacuous pass"""
    adult = [e for e in DEFAULT_ENTRIES if e.adult]
    assert any("Synthetic" in e.movie.title for e in adult)  # search would match
    source_genres = next(e.movie for e in DEFAULT_ENTRIES if e.movie.id == SOURCE_ID).genre_ids
    assert any(e.movie.genre_ids & source_genres for e in adult)  # recommendations would match


def test_get_movie_returns_known_movies_including_adult_ones() -> None:
    """Same contract as TmdbProvider.get_movie (D-71): lists filter adult, lookups do not"""
    provider = FakeProvider()
    adult_id = min(ADULT_IDS)
    assert provider.get_movie(adult_id) is not None
    assert provider.get_movie(SOURCE_ID) == next(
        e.movie for e in DEFAULT_ENTRIES if e.movie.id == SOURCE_ID
    )
    assert provider.get_movie(1) is None


def test_recommendations_and_similar_for_an_unknown_id_are_unavailable() -> None:
    """taste-profile-and-recommendations 10.2: like TmdbProvider, a 404 here is a failed call"""
    provider = FakeProvider()
    with pytest.raises(ProviderUnavailable):
        provider.recommendations(1)
    with pytest.raises(ProviderUnavailable):
        provider.similar(1)


def test_search_is_case_insensitive_and_blank_queries_match_nothing() -> None:
    """movie-data-api.md, TMDB mapping (search_movies)"""
    provider = FakeProvider()
    assert [m.id for m in provider.search_movies("QUIET robot")] == [9003]
    assert provider.search_movies("  ") == []
    assert provider.search_movies("no such title") == []


def test_discover_returns_movies_with_any_of_the_genres() -> None:
    """movie-data-api.md, Adapter interface: any of the genres"""
    movies = FakeProvider().discover_by_genres([4, 7])
    assert movies
    assert all(m.genre_ids & {4, 7} for m in movies)
    assert {m.id for m in movies} == {
        e.movie.id for e in DEFAULT_ENTRIES if not e.adult and e.movie.genre_ids & {4, 7}
    }
    assert FakeProvider().discover_by_genres([]) == []


def test_recommendations_and_similar_exclude_the_source_and_share_a_genre() -> None:
    """movie-data-api.md, Adapter interface"""
    provider = FakeProvider()
    source = provider.get_movie(SOURCE_ID)
    assert source is not None
    for movies in (provider.recommendations(SOURCE_ID), provider.similar(SOURCE_ID)):
        assert movies
        assert SOURCE_ID not in {m.id for m in movies}
        assert all(m.genre_ids & source.genre_ids for m in movies)


def test_similar_puts_the_most_shared_genres_first() -> None:
    """movie-data-api.md, Adapter interface: `similar` is ordered, and ties go to the lower ID"""
    movies = FakeProvider().similar(SOURCE_ID)
    source = FakeProvider().get_movie(SOURCE_ID)
    assert source is not None
    keys = [(-len(m.genre_ids & source.genre_ids), m.id) for m in movies]
    assert keys == sorted(keys)


def test_lists_are_paged_and_deterministic() -> None:
    """movie-data-api.md, Adapter interface: `page` starts at 1"""
    entries = [
        FakeEntry(Movie(1000 + i, f"Synthetic Bulk {i}", 2000, None, frozenset({1})))
        for i in range(PAGE_SIZE + 5)
    ]
    provider = FakeProvider(entries)
    first, second = provider.popular(1), provider.popular(2)
    assert len(first) == PAGE_SIZE
    assert len(second) == 5
    assert provider.popular(3) == []
    assert first == provider.popular(1)
    assert [m.id for m in first + second] == [e.movie.id for e in entries]
    assert len(provider.discover_by_genres([1], 2)) == 5
    assert len(provider.search_movies("Bulk", 2)) == 5


@pytest.mark.parametrize("call", ["popular", "search_movies", "discover_by_genres"])
def test_page_numbers_start_at_one(call: str) -> None:
    """movie-data-api.md, Adapter interface"""
    provider = FakeProvider()
    calls: dict[str, Callable[[], Any]] = {
        "popular": lambda: provider.popular(0),
        "search_movies": lambda: provider.search_movies("Synthetic", 0),
        "discover_by_genres": lambda: provider.discover_by_genres([1], 0),
    }
    with pytest.raises(ValueError, match="page"):
        calls[call]()


def test_genres_are_returned_as_a_copy() -> None:
    """movie-data-api.md, Adapter interface (list_genres)"""
    provider = FakeProvider()
    genres = provider.list_genres()
    assert genres and all(isinstance(g, Genre) for g in genres)
    genres.clear()
    assert provider.list_genres()
