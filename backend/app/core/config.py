"""Settings read from environment variables (`structure.md`, core/config).

Error messages name the variable but never repeat its value, because some values are secrets.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field

MOVIE_PROVIDERS = ("tmdb", "fake")
DEFAULT_SESSION_DAYS = 7  # taste-profile-and-recommendations 2.6, tunable only through DECISIONS.md


class ConfigError(Exception):
    """A required setting is missing or has an invalid value."""


@dataclass(frozen=True)
class Settings:
    database_url: str
    frontend_origin: str
    movie_api_token: str | None = field(default=None, repr=False)
    session_days: int = DEFAULT_SESSION_DAYS
    cookie_secure: bool = False
    # "fake" serves synthetic Movies and never builds a TMDB client, even if a token is set (D-72).
    movie_provider: str = "tmdb"

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> Settings:
        return cls(
            database_url=database_url_from_env(environ),
            frontend_origin=_required(environ, "FRONTEND_ORIGIN"),
            movie_api_token=environ.get("MOVIE_API_TOKEN") or None,
            session_days=_positive_int(environ, "SESSION_DAYS", DEFAULT_SESSION_DAYS),
            cookie_secure=_boolean(environ, "COOKIE_SECURE", default=False),
            movie_provider=_choice(environ, "MOVIE_PROVIDER", MOVIE_PROVIDERS, "tmdb"),
        )


def database_url_from_env(environ: Mapping[str, str]) -> str:
    """Only the database URL; Alembic needs nothing else."""
    return _required(environ, "DATABASE_URL")


def _required(environ: Mapping[str, str], name: str) -> str:
    value = environ.get(name, "").strip()
    if not value:
        raise ConfigError(f"The environment variable {name} is not set.")
    return value


def _positive_int(environ: Mapping[str, str], name: str, default: int) -> int:
    raw = environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError:
        raise ConfigError(f"The environment variable {name} must be a whole number.") from None
    if value < 1:
        raise ConfigError(f"The environment variable {name} must be at least 1.")
    return value


def _boolean(environ: Mapping[str, str], name: str, *, default: bool) -> bool:
    raw = environ.get(name, "").strip().lower()
    if not raw:
        return default
    if raw in {"true", "1", "yes"}:
        return True
    if raw in {"false", "0", "no"}:
        return False
    raise ConfigError(f"The environment variable {name} must be true or false.")


def _choice(environ: Mapping[str, str], name: str, allowed: tuple[str, ...], default: str) -> str:
    raw = environ.get(name, "").strip().lower()
    if not raw:
        return default
    if raw not in allowed:
        raise ConfigError(f"The environment variable {name} must be one of: {', '.join(allowed)}.")
    return raw
