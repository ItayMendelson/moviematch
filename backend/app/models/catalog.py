"""Tables owned by `MovieCatalog` (`taste-profile-and-recommendations` design, Data Models).

They hold Movie Data Provider data only within the limits of D-28 and `movie-data-api.md`,
"Caching". Ratings and Room data refer to a Movie by its integer ID and have no foreign key here,
so a purged row never deletes user data.
"""

from datetime import datetime

from sqlalchemy import JSON, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UTCDateTime


class StoredMovie(Base):
    """Details of one Movie: title, year, poster path and genre IDs."""

    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)  # provider's ID
    title: Mapped[str] = mapped_column(Text())
    year: Mapped[int | None] = mapped_column()
    poster_path: Mapped[str | None] = mapped_column(Text())
    genre_ids: Mapped[list[int]] = mapped_column(JSON())
    fetched_at: Mapped[datetime] = mapped_column(UTCDateTime())


class StoredGenre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)  # provider's ID
    name: Mapped[str] = mapped_column(Text())
    fetched_at: Mapped[datetime] = mapped_column(UTCDateTime())


class ProviderCacheEntry(Base):
    """One cached provider list: the Movie IDs in the provider's order."""

    __tablename__ = "provider_cache"

    key: Mapped[str] = mapped_column(Text(), primary_key=True)  # method and parameters
    movie_ids: Mapped[list[int]] = mapped_column(JSON())
    fetched_at: Mapped[datetime] = mapped_column(UTCDateTime())
