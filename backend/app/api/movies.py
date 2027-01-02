"""Shared endpoints: title search and genre list (`taste-profile-and-recommendations` design 3.1).

Used by `movie-night-rooms` (Inspiration Movie search 3.12, Allowed genre list 3.4). Routers
validate input and delegate; the caching and provider rules are in `MovieCatalog`.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict

from app.core.auth import Actor, get_actor, require_signed_in
from app.providers.base import Genre, Movie, poster_url
from app.services.movie_catalog import MovieCatalog

MAX_QUERY_LENGTH = 100  # [100] characters, D-72

router = APIRouter(prefix="/api")


class MovieOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    title: str
    year: int | None
    poster_url: str | None


class MovieSearchOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    movies: list[MovieOut]


class GenreOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    name: str


class GenreListOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    genres: list[GenreOut]


def get_catalog(request: Request) -> MovieCatalog:
    catalog: MovieCatalog = request.app.state.catalog
    return catalog


ActorDep = Annotated[Actor, Depends(get_actor)]
CatalogDep = Annotated[MovieCatalog, Depends(get_catalog)]


@router.get("/movies/search")
def search_movies(
    q: Annotated[str, Query(max_length=MAX_QUERY_LENGTH)],
    actor: ActorDep,
    catalog: CatalogDep,
) -> MovieSearchOut:
    require_signed_in(actor)  # a Registered User or a Guest
    return MovieSearchOut(movies=[_movie_out(m) for m in catalog.search_movies(q)])


@router.get("/genres")
def list_genres(actor: ActorDep, catalog: CatalogDep) -> GenreListOut:
    require_signed_in(actor)
    return GenreListOut(genres=[_genre_out(g) for g in catalog.list_genres()])


def _movie_out(movie: Movie) -> MovieOut:
    return MovieOut(
        id=movie.id, title=movie.title, year=movie.year, poster_url=poster_url(movie.poster_path)
    )


def _genre_out(genre: Genre) -> GenreOut:
    return GenreOut(id=genre.id, name=genre.name)
