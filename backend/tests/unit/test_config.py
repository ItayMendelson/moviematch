"""core/config: settings from environment variables (structure.md, D-64)."""

import pytest

from app.core.config import ConfigError, Settings

BASE = {"DATABASE_URL": "sqlite:////data/moviematch.db", "FRONTEND_ORIGIN": "http://x.test"}


def test_reads_required_values_and_defaults() -> None:
    settings = Settings.from_env(BASE)
    assert settings.database_url == BASE["DATABASE_URL"]
    assert settings.frontend_origin == BASE["FRONTEND_ORIGIN"]
    assert settings.movie_api_token is None
    assert settings.session_days == 7
    assert settings.cookie_secure is False
    assert settings.movie_provider == "tmdb"


@pytest.mark.parametrize("missing", ["DATABASE_URL", "FRONTEND_ORIGIN"])
def test_missing_required_variable_names_it(missing: str) -> None:
    environ = {k: v for k, v in BASE.items() if k != missing}
    with pytest.raises(ConfigError, match=missing):
        Settings.from_env(environ)


@pytest.mark.parametrize("raw", ["0", "-3", "seven-SECRETVALUE"])
def test_invalid_session_days_is_rejected_without_echoing_the_value(raw: str) -> None:
    with pytest.raises(ConfigError, match="SESSION_DAYS") as info:
        Settings.from_env({**BASE, "SESSION_DAYS": raw})
    assert raw not in str(info.value)


@pytest.mark.parametrize(("raw", "expected"), [("true", True), ("FALSE", False), ("1", True)])
def test_cookie_secure_is_parsed(raw: str, expected: bool) -> None:
    assert Settings.from_env({**BASE, "COOKIE_SECURE": raw}).cookie_secure is expected


def test_invalid_cookie_secure_is_rejected() -> None:
    with pytest.raises(ConfigError, match="COOKIE_SECURE"):
        Settings.from_env({**BASE, "COOKIE_SECURE": "maybe"})


def test_provider_token_is_not_shown_in_repr() -> None:
    marker = "MARKER-VALUE-123"
    settings = Settings.from_env({**BASE, "MOVIE_API_TOKEN": marker})
    assert settings.movie_api_token == marker
    assert marker not in repr(settings)


@pytest.mark.parametrize(
    ("raw", "expected"), [("fake", "fake"), ("TMDB", "tmdb"), (" Fake ", "fake")]
)
def test_movie_provider_is_parsed(raw: str, expected: str) -> None:
    """D-72"""
    assert Settings.from_env({**BASE, "MOVIE_PROVIDER": raw}).movie_provider == expected


def test_invalid_movie_provider_is_rejected_without_echoing_the_value() -> None:
    """D-72"""
    with pytest.raises(ConfigError, match="MOVIE_PROVIDER") as info:
        Settings.from_env({**BASE, "MOVIE_PROVIDER": "imdb-SECRETVALUE"})
    assert "SECRETVALUE" not in str(info.value)
