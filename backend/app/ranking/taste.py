"""Taste Profile: genre affinity and taste match (design section 3.2; D-19, R-1).

Pure functions. They import nothing from providers, models, the network, the clock or random
modules. The caller loads the Ratings and their genres and passes them in.

`skip` Ratings are removed before any calculation (BR-3), so they change neither an affinity,
nor a taste match, nor the initialization status.
"""

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class RatingValue(StrEnum):
    LOVE = "love"
    LIKE = "like"
    DISLIKE = "dislike"
    SKIP = "skip"


# D-19. `skip` has no weight: it is removed before the calculation.
RATING_WEIGHTS: Mapping[RatingValue, int] = {
    RatingValue.LOVE: 2,
    RatingValue.LIKE: 1,
    RatingValue.DISLIKE: -2,
}

# BR-11, [10] non-skip Ratings. A tunable value: change it only through docs/DECISIONS.md.
INITIALIZATION_THRESHOLD = 10

NEUTRAL_AFFINITY = 0.5


@dataclass(frozen=True)
class RatedMovie:
    """One Rating of a user, with the genres of the rated Movie.

    `updated_at` is input data, so that the seed order does not need a clock. A caller passes
    exactly one Rating per Movie (6.2).
    """

    movie_id: int
    value: RatingValue
    genre_ids: frozenset[int]
    updated_at: datetime


def non_skip(ratings: Iterable[RatedMovie]) -> list[RatedMovie]:
    """Remove `skip` Ratings (BR-3, 6.3, 7.1)."""
    return [r for r in ratings if r.value is not RatingValue.SKIP]


def is_initialized(ratings: Iterable[RatedMovie]) -> bool:
    """True when at least [10] Ratings other than `skip` exist (7.2, 7.4, BR-11)."""
    return len(non_skip(ratings)) >= INITIALIZATION_THRESHOLD


def genre_affinities(ratings: Iterable[RatedMovie]) -> dict[int, float]:
    """Return `a_g` in (0, 1) for every genre with at least one non-skip Rating.

    A_g = sum of weights / (n_g + 1), with A_g in (-2, 2), and a_g = (A_g + 2) / 4.
    A genre that is absent from the result has n_g = 0 and the neutral affinity 0.5.
    """
    weight_sums: dict[int, int] = {}
    counts: dict[int, int] = {}
    for rating in non_skip(ratings):
        weight = RATING_WEIGHTS[rating.value]
        for genre_id in rating.genre_ids:
            weight_sums[genre_id] = weight_sums.get(genre_id, 0) + weight
            counts[genre_id] = counts.get(genre_id, 0) + 1
    return {
        genre_id: (weight_sums[genre_id] / (counts[genre_id] + 1) + 2) / 4 for genre_id in counts
    }


def taste_match(genre_ids: Collection[int], affinities: Mapping[int, float]) -> float:
    """Return T(c): the mean of `a_g` over the genres of a Movie, in (0, 1).

    A genre without a Rating counts as 0.5. A Movie without genres gets 0.5.
    """
    unique_genres = sorted(set(genre_ids))  # fixed summation order keeps the result reproducible
    if not unique_genres:
        return NEUTRAL_AFFINITY
    total = sum(affinities.get(g, NEUTRAL_AFFINITY) for g in unique_genres)
    return total / len(unique_genres)
