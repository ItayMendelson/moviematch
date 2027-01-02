"""Synthetic data for the ranking tests, including the verified example of design section 3.2."""

from datetime import UTC, datetime, timedelta

from app.ranking.taste import RatedMovie, RatingValue

SF, ACT, DRA, COM, HOR = 1, 2, 3, 4, 5  # synthetic genre IDs

_EPOCH = datetime(2027, 1, 1, tzinfo=UTC)


def at(day: int) -> datetime:
    """A fixed timestamp, so that no test depends on the wall clock."""
    return _EPOCH + timedelta(days=day)


def rated(
    movie_id: int,
    value: RatingValue,
    genres: tuple[int, ...] = (),
    day: int | None = None,
) -> RatedMovie:
    return RatedMovie(movie_id, value, frozenset(genres), at(movie_id if day is None else day))


L, K, D, S = RatingValue.LOVE, RatingValue.LIKE, RatingValue.DISLIKE, RatingValue.SKIP


def design_example_ratings(*, with_skip: bool = True) -> list[RatedMovie]:
    """The eleven Ratings of design section 3.2; rating number n is Movie ID n, oldest first."""
    ratings = [
        rated(1, L, (SF, ACT)),
        rated(2, L, (SF,)),
        rated(3, L, (SF, DRA)),
        rated(4, K, (ACT,)),
        rated(5, K, (COM,)),
        rated(6, K, (DRA,)),
        rated(7, D, (HOR,)),
        rated(8, D, (HOR, ACT)),
        rated(9, K, (SF, ACT)),
        rated(10, D, (COM,)),
    ]
    if with_skip:
        ratings.append(rated(11, S, (HOR,)))
    return ratings
