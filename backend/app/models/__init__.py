"""Importing this package registers every table on `Base.metadata`."""

from app.models.base import Base
from app.models.catalog import ProviderCacheEntry, StoredGenre, StoredMovie
from app.models.room import InspirationMovie, Participant, Room, SessionPreference
from app.models.user import User
from app.models.user_session import UserSession
from app.models.voting import GroupRecommendation, RankedMovie, Vote

__all__ = [
    "Base",
    "GroupRecommendation",
    "InspirationMovie",
    "Participant",
    "ProviderCacheEntry",
    "RankedMovie",
    "Room",
    "SessionPreference",
    "StoredGenre",
    "StoredMovie",
    "User",
    "UserSession",
    "Vote",
]
