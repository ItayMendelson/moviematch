"""Importing this package registers every table on `Base.metadata`."""

from app.models.base import Base
from app.models.catalog import ProviderCacheEntry, StoredGenre, StoredMovie
from app.models.room import InspirationMovie, Participant, Room, SessionPreference
from app.models.user import User
from app.models.user_session import UserSession

__all__ = [
    "Base",
    "InspirationMovie",
    "Participant",
    "ProviderCacheEntry",
    "Room",
    "SessionPreference",
    "StoredGenre",
    "StoredMovie",
    "User",
    "UserSession",
]
