"""Personal Recommendations: seeds, similarity support and personal score (design section 3.3).

D-20, R-2, D-34. Pure functions: the provider lists `L(s)` are passed in as data, so this module
never reaches a provider, database, network, clock or random source.
"""

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass

from app.ranking.taste import (
    RATING_WEIGHTS,
    RatedMovie,
    RatingValue,
    genre_affinities,
    taste_match,
)

MAX_SEEDS = 5  # [5], D-20
MAX_RECOMMENDATIONS = 10  # [10], 8.1
TASTE_WEIGHT = 0.6  # D-20
SIMILARITY_WEIGHT = 0.4  # D-20
SCORE_DECIMALS = 6  # D-34

# Ratings whose Movies are removed from the candidates (8.2, D-14). `skip` is not in this set (8.9).
_EXCLUDING_VALUES = frozenset({RatingValue.LOVE, RatingValue.LIKE, RatingValue.DISLIKE})


@dataclass(frozen=True)
class Candidate:
    """A Movie from the candidate pool, with its genres."""

    movie_id: int
    genre_ids: frozenset[int]


@dataclass(frozen=True)
class ScoredMovie:
    """A recommended Movie and its personal score, rounded to 6 decimals."""

    movie_id: int
    score: float


def select_seeds(ratings: Iterable[RatedMovie]) -> list[RatedMovie]:
    """Return the seeds: `love` Ratings first, then `like`, at most [5] in total.

    Within one value the most recently updated come first, and ties go to the lower Movie ID.
    """
    positive = [r for r in ratings if r.value in (RatingValue.LOVE, RatingValue.LIKE)]
    # Sort keys applied from least to most significant; the sort is stable.
    positive.sort(key=lambda r: r.movie_id)
    positive.sort(key=lambda r: r.updated_at, reverse=True)
    positive.sort(key=lambda r: r.value is not RatingValue.LOVE)
    return positive[:MAX_SEEDS]


def similarity_support(
    movie_id: int,
    seeds: Iterable[RatedMovie],
    seed_lists: Mapping[int, Collection[int]],
) -> float:
    """Return S(c) in [0, 1]: the weight of the seeds whose list contains the Movie, over the
    total seed weight. A seed without a list counts in the total and supports nothing.
    S(c) = 0 when there are no seeds.
    """
    total = 0
    supporting = 0
    for seed in seeds:
        weight = RATING_WEIGHTS[seed.value]
        total += weight
        if movie_id in seed_lists.get(seed.movie_id, ()):
            supporting += weight
    return supporting / total if total else 0.0


def personal_score(taste: float, similarity: float) -> float:
    """P(c) = 0.6 * T(c) + 0.4 * S(c), in [0, 1]."""
    return TASTE_WEIGHT * taste + SIMILARITY_WEIGHT * similarity


def _merge_duplicates(candidates: Iterable[Candidate]) -> dict[int, frozenset[int]]:
    """Merge candidates with the same Movie ID. Genres are united, so that the result does not
    depend on the order of the input.
    """
    merged: dict[int, frozenset[int]] = {}
    for candidate in candidates:
        merged[candidate.movie_id] = merged.get(candidate.movie_id, frozenset()) | (
            candidate.genre_ids
        )
    return merged


def rank_personal(
    ratings: Iterable[RatedMovie],
    candidates: Iterable[Candidate],
    seed_lists: Mapping[int, Collection[int]],
) -> list[ScoredMovie]:
    """Return up to [10] Eligible Movies, best first.

    Eligible means not rated `love`, `like` or `dislike` (8.2); a `skip` Rating keeps the Movie
    eligible and does not change its score (8.9, BR-3). The order is `P` rounded to 6 decimals,
    highest first, then ascending Movie ID (8.1, 8.3, D-34). Fewer than [10] Eligible Movies
    give a shorter list, and none give an empty list (8.7).

    `seed_lists` maps a seed's Movie ID to its provider list L(s). The caller obtains the seeds
    with `select_seeds`. The caller also checks that the profile is initialized (8.6).
    """
    rating_list = list(ratings)
    affinities = genre_affinities(rating_list)
    seeds = select_seeds(rating_list)
    excluded = {r.movie_id for r in rating_list if r.value in _EXCLUDING_VALUES}

    scored = [
        ScoredMovie(
            movie_id=movie_id,
            score=round(
                personal_score(
                    taste_match(genre_ids, affinities),
                    similarity_support(movie_id, seeds, seed_lists),
                ),
                SCORE_DECIMALS,
            ),
        )
        for movie_id, genre_ids in _merge_duplicates(candidates).items()
        if movie_id not in excluded
    ]
    scored.sort(key=lambda m: (-m.score, m.movie_id))
    return scored[:MAX_RECOMMENDATIONS]
