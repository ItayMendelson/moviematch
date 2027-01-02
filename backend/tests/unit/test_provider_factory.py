"""Which provider the app builds from its settings (D-72). Nothing here reaches the network."""

import httpx
import pytest

from app.core.config import Settings
from app.providers.base import ProviderUnavailable
from app.providers.factory import UnconfiguredProvider, provider_from_settings
from app.providers.fake import FakeProvider
from app.providers.tmdb import TmdbProvider

TOKEN = "synthetic-token-not-a-real-secret"  # noqa: S105


def settings(**kwargs: object) -> Settings:
    return Settings(database_url="sqlite://", frontend_origin="http://frontend.test", **kwargs)  # type: ignore[arg-type]


def test_fake_provider_setting_builds_the_fake_even_with_a_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """D-72: the offline demo cannot reach TMDB, whatever the token setting is"""

    def no_tmdb(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("A TMDB client was built for MOVIE_PROVIDER=fake.")

    monkeypatch.setattr("app.providers.factory.TmdbProvider", no_tmdb)
    provider = provider_from_settings(settings(movie_provider="fake", movie_api_token=TOKEN))
    assert isinstance(provider, FakeProvider)
    assert provider.popular()  # works offline


def test_tmdb_setting_with_a_token_builds_the_tmdb_adapter_without_a_request() -> None:
    """D-72: building the adapter makes no request (the test guard would fail on one)"""
    provider = provider_from_settings(settings(movie_api_token=TOKEN))
    assert isinstance(provider, TmdbProvider)
    assert TOKEN not in repr(provider)
    provider.close()


def test_tmdb_setting_without_a_token_fails_visibly_and_never_uses_the_network() -> None:
    """D-72: no token gives ProviderUnavailable (503), not a live request"""
    provider = provider_from_settings(settings())
    assert isinstance(provider, UnconfiguredProvider)
    calls = [
        lambda: provider.search_movies("x"),
        lambda: provider.get_movie(1),
        provider.list_genres,
        provider.popular,
        lambda: provider.recommendations(1),
        lambda: provider.similar(1),
        lambda: provider.discover_by_genres([1]),
    ]
    assert len(calls) == 7
    for call in calls:
        with pytest.raises(ProviderUnavailable):
            call()


def test_the_test_guard_blocks_a_real_transport() -> None:
    """A TmdbProvider without a mock transport must fail in tests, not call TMDB"""
    provider = TmdbProvider(TOKEN)
    with pytest.raises(AssertionError, match="live network"):
        provider._client.get("/movie/popular")  # noqa: SLF001
    assert httpx.HTTPTransport is not None
