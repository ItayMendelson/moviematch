"""Importing this package registers every table on `Base.metadata`."""

from app.models.base import Base
from app.models.catalog import ProviderCacheEntry, StoredGenre, StoredMovie
from app.models.user import User
from app.models.user_session import UserSession

__all__ = [
    "Base",
    "ProviderCacheEntry",
    "StoredGenre",
    "StoredMovie",
    "User",
    "UserSession",
]
