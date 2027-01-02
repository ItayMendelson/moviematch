"""ranking.taste: genre affinity, taste match T(c) and initialization (design section 3.2)."""

import pytest

from app.ranking.taste import (
    INITIALIZATION_THRESHOLD,
    genre_affinities,
    is_initialized,
    taste_match,
)
from tests.unit.ranking_examples import (
    ACT,
    COM,
    DRA,
    HOR,
    SF,
    D,
    K,
    L,
    S,
    design_example_ratings,
    rated,
)


def test_req_7_1_design_example_affinities() -> None:
    """taste-profile-and-recommendations 7.1 (design 3.2, verified example)"""
    a = genre_affinities(design_example_ratings())
    assert a[SF] == pytest.approx(0.850)  # A = 7 / 5 = 1.4
    assert a[DRA] == pytest.approx(0.750)  # A = 3 / 3 = 1.0
    assert a[ACT] == pytest.approx(0.600)  # A = 2 / 5 = 0.4
    assert a[COM] == pytest.approx(0.4167, abs=1e-4)  # A = -1 / 3
    assert a[HOR] == pytest.approx(0.1667, abs=1e-4)  # A = -4 / 3, the skip is not counted


def test_req_7_1_rating_weights_love_like_dislike() -> None:
    """taste-profile-and-recommendations 7.1 (D-19: love +2, like +1, dislike -2)"""
    assert genre_affinities([rated(1, L, (SF,))])[SF] == pytest.approx((2 / 2 + 2) / 4)
    assert genre_affinities([rated(1, K, (SF,))])[SF] == pytest.approx((1 / 2 + 2) / 4)
    assert genre_affinities([rated(1, D, (SF,))])[SF] == pytest.approx((-2 / 2 + 2) / 4)


def test_req_7_1_smoothing_keeps_affinity_strictly_inside_zero_and_one() -> None:
    """taste-profile-and-recommendations 7.1 (smoothing +1)"""
    many_loves = [rated(i, L, (SF,)) for i in range(1, 200)]
    many_dislikes = [rated(i, D, (HOR,)) for i in range(1, 200)]
    assert 0.5 < genre_affinities(many_loves)[SF] < 1.0
    assert 0.0 < genre_affinities(many_dislikes)[HOR] < 0.5


def test_req_7_1_unrated_genre_is_neutral() -> None:
    """taste-profile-and-recommendations 7.1 (a_g = 0.5 when n_g = 0)"""
    a = genre_affinities([rated(1, L, (SF,))])
    assert COM not in a
    assert taste_match({COM}, a) == 0.5


def test_req_7_1_taste_match_is_mean_of_genre_affinities() -> None:
    """taste-profile-and-recommendations 7.1 (design 3.3 Example A: T(X) = 0.725)"""
    a = genre_affinities(design_example_ratings())
    assert taste_match({SF, ACT}, a) == pytest.approx(0.725)
    assert taste_match({COM, DRA}, a) == pytest.approx(0.5833, abs=1e-4)
    assert taste_match({HOR}, a) == pytest.approx(0.1667, abs=1e-4)


def test_req_7_1_taste_match_without_genres_is_neutral() -> None:
    """taste-profile-and-recommendations 7.1 (T(c) = 0.5 if c has no genres)"""
    assert taste_match(set(), genre_affinities(design_example_ratings())) == 0.5


def test_req_7_1_taste_match_counts_an_unrated_genre_as_neutral() -> None:
    """taste-profile-and-recommendations 7.1 (design 3.3 Example B: Horror-Comedy)"""
    a = genre_affinities([rated(i, D, (HOR,)) for i in range(1, 11)])
    assert a[HOR] == pytest.approx(0.0455, abs=1e-4)  # A = -20 / 11
    assert taste_match({HOR, COM}, a) == pytest.approx((a[HOR] + 0.5) / 2)


def test_req_6_3_skip_does_not_change_any_affinity() -> None:
    """taste-profile-and-recommendations 6.3 (BR-3): skips are removed before the calculation"""
    base = design_example_ratings(with_skip=False)
    with_skips = [*base, rated(11, S, (HOR,)), rated(12, S, (SF, ACT, COM)), rated(13, S, ())]
    assert genre_affinities(with_skips) == genre_affinities(base)


def test_req_6_3_skip_is_not_a_dislike_for_a_genre() -> None:
    """taste-profile-and-recommendations 6.3"""
    assert genre_affinities([rated(1, S, (HOR,))]) == {}


def test_req_6_3_skip_does_not_count_toward_initialization() -> None:
    """taste-profile-and-recommendations 6.3"""
    nine = [rated(i, L, (SF,)) for i in range(1, 10)]
    assert not is_initialized([*nine, *[rated(i, S, (SF,)) for i in range(100, 120)]])


def test_req_7_2_initialized_at_exactly_ten_non_skip_ratings() -> None:
    """taste-profile-and-recommendations 7.2"""
    assert INITIALIZATION_THRESHOLD == 10
    nine = [rated(i, K, (SF,)) for i in range(1, 10)]
    assert not is_initialized(nine)
    assert is_initialized([*nine, rated(10, D, (HOR,))])
    assert is_initialized(design_example_ratings())  # ten non-skip plus one skip


def test_req_7_4_replacing_a_rating_with_skip_uninitializes() -> None:
    """taste-profile-and-recommendations 7.4"""
    ratings = design_example_ratings(with_skip=False)
    assert is_initialized(ratings)
    changed = [*ratings[:-1], rated(10, S, (COM,))]
    assert not is_initialized(changed)


def test_req_7_1_profile_is_derived_only_from_the_given_non_skip_ratings() -> None:
    """taste-profile-and-recommendations 7.1"""
    assert genre_affinities([]) == {}
    assert not is_initialized([])
