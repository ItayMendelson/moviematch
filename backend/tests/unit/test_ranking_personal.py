"""ranking.personal: seeds, S(c), P(c), eligibility and ordering (design section 3.3)."""

import random

import pytest

from app.ranking.personal import (
    Candidate,
    ScoredMovie,
    personal_score,
    rank_personal,
    select_seeds,
    similarity_support,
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

X, Y, Z = 101, 102, 103  # synthetic candidate Movie IDs of design Example A


def _cand(movie_id: int, *genres: int) -> Candidate:
    return Candidate(movie_id, frozenset(genres))


def _example_a_candidates() -> list[Candidate]:
    return [_cand(X, SF, ACT), _cand(Y, COM, DRA), _cand(Z, HOR)]


# L(s) of Example A: X is in the lists of #1, #2 and #9, Y in the list of #6, Z in none.
_EXAMPLE_A_LISTS = {1: [X], 2: [X], 3: [], 9: [X], 6: [Y]}


def _ids(result: list[ScoredMovie]) -> list[int]:
    return [m.movie_id for m in result]


# --- Seeds ---------------------------------------------------------------------------------


def test_req_8_1_example_a_seeds_are_three_loves_and_two_most_recent_likes() -> None:
    """taste-profile-and-recommendations 8.1 (design 3.3 Example A)"""
    seeds = select_seeds(design_example_ratings())
    # Loves newest first (#3, #2, #1), then the two most recent likes (#9, #6).
    assert [s.movie_id for s in seeds] == [3, 2, 1, 9, 6]


def test_req_8_3_seeds_love_before_like_newest_first_then_lowest_id() -> None:
    """taste-profile-and-recommendations 8.3 (seed order is deterministic)"""
    ratings = [
        rated(30, K, day=50),
        rated(20, L, day=1),
        rated(11, L, day=10),
        rated(10, L, day=10),  # same day as 11: the lower ID comes first
        rated(40, K, day=60),
    ]
    assert [s.movie_id for s in select_seeds(ratings)] == [10, 11, 20, 40, 30]


def test_req_8_3_at_most_five_seeds() -> None:
    """taste-profile-and-recommendations 8.3"""
    ratings = [rated(i, K, day=i) for i in range(1, 9)] + [rated(50, L, day=0)]
    seeds = select_seeds(ratings)
    assert [s.movie_id for s in seeds] == [50, 8, 7, 6, 5]


def test_req_8_3_seed_limit_cannot_be_overridden() -> None:
    """taste-profile-and-recommendations 8.3 (D-20: at most [5] seeds)"""
    ratings = [rated(i, L, day=i) for i in range(1, 30)]
    assert len(select_seeds(ratings)) == 5
    with pytest.raises(TypeError):
        select_seeds(ratings, max_seeds=20)  # type: ignore[call-arg]


def test_req_6_3_skip_and_dislike_are_never_seeds() -> None:
    """taste-profile-and-recommendations 6.3"""
    ratings = [rated(1, S, day=99), rated(2, D, day=98), rated(3, K, day=1)]
    assert [s.movie_id for s in select_seeds(ratings)] == [3]


# --- S(c) and P(c) -------------------------------------------------------------------------


def test_req_8_1_example_a_similarity_support() -> None:
    """taste-profile-and-recommendations 8.1 (design 3.3 Example A: S = 5/8, 1/8, 0)"""
    seeds = select_seeds(design_example_ratings())
    assert similarity_support(X, seeds, _EXAMPLE_A_LISTS) == pytest.approx(5 / 8)
    assert similarity_support(Y, seeds, _EXAMPLE_A_LISTS) == pytest.approx(1 / 8)
    assert similarity_support(Z, seeds, _EXAMPLE_A_LISTS) == 0.0


def test_req_8_1_similarity_is_zero_without_seeds() -> None:
    """taste-profile-and-recommendations 8.1 (S(c) = 0 when there are no seeds)"""
    assert similarity_support(X, [], {}) == 0.0


def test_req_8_1_seed_with_empty_list_still_counts_in_the_total() -> None:
    """taste-profile-and-recommendations 8.1"""
    seeds = [rated(1, L), rated(2, K)]  # weights 2 and 1
    assert similarity_support(X, seeds, {2: [X]}) == pytest.approx(1 / 3)
    assert similarity_support(X, seeds, {1: [X], 2: []}) == pytest.approx(2 / 3)


def test_req_8_1_similarity_is_one_when_every_seed_lists_the_movie() -> None:
    """taste-profile-and-recommendations 8.1"""
    seeds = [rated(1, L), rated(2, K)]
    assert similarity_support(X, seeds, {1: [X, X], 2: [X]}) == 1.0


def test_req_8_1_personal_score_weights_taste_06_and_similarity_04() -> None:
    """taste-profile-and-recommendations 8.1 (D-20)"""
    assert personal_score(0.725, 0.625) == pytest.approx(0.685)
    assert personal_score(1.0, 1.0) == pytest.approx(1.0)
    assert personal_score(0.0, 0.0) == 0.0


# --- Example A and B -----------------------------------------------------------------------


def test_req_8_1_example_a_scores_and_order() -> None:
    """taste-profile-and-recommendations 8.1 (design 3.3 Example A: X 0.685, Y 0.400, Z 0.100)"""
    result = rank_personal(design_example_ratings(), _example_a_candidates(), _EXAMPLE_A_LISTS)
    assert _ids(result) == [X, Y, Z]
    assert [m.score for m in result] == pytest.approx([0.685, 0.400, 0.100], abs=1e-3)
    assert result[0].score == 0.685  # exact after rounding to 6 decimals


def test_req_8_9_example_a_skipped_candidate_stays_eligible_with_the_same_score() -> None:
    """taste-profile-and-recommendations 8.9 (design 3.3: X rated skip keeps 0.685)"""
    ratings = [*design_example_ratings(), rated(X, S, (SF, ACT))]
    result = rank_personal(ratings, _example_a_candidates(), _EXAMPLE_A_LISTS)
    assert _ids(result) == [X, Y, Z]
    assert result[0].score == 0.685


def test_req_8_1_example_b_no_seeds_ranks_comedy_before_horror_comedy() -> None:
    """taste-profile-and-recommendations 8.1 (design 3.3 Example B: 0.300 and 0.164)"""
    ratings = [rated(i, D, (HOR,)) for i in range(1, 11)]
    candidates = [_cand(201, HOR, COM), _cand(202, COM)]
    result = rank_personal(ratings, candidates, {})
    assert _ids(result) == [202, 201]
    assert result[0].score == pytest.approx(0.300)
    assert result[1].score == pytest.approx(0.164, abs=1e-3)


# --- Eligibility ---------------------------------------------------------------------------


def test_req_8_2_rated_love_like_and_dislike_movies_are_excluded() -> None:
    """taste-profile-and-recommendations 8.2 (D-14, BR-17)"""
    ratings = [rated(1, L, (SF,)), rated(2, K, (SF,)), rated(3, D, (HOR,)), rated(4, K, (SF,))]
    candidates = [_cand(1, SF), _cand(2, SF), _cand(3, HOR), _cand(5, SF)]
    assert _ids(rank_personal(ratings, candidates, {4: [1, 2, 3, 5]})) == [5]


def test_req_8_9_skipped_movie_is_eligible_and_not_penalised() -> None:
    """taste-profile-and-recommendations 8.9 (BR-3)"""
    ratings = [rated(1, L, (SF,)), rated(9, S, (SF,))]
    candidates = [_cand(9, SF), _cand(10, SF)]
    result = rank_personal(ratings, candidates, {1: [9, 10]})
    assert _ids(result) == [9, 10]
    assert result[0].score == result[1].score


def test_req_8_9_adding_skips_does_not_change_scores_or_order() -> None:
    """taste-profile-and-recommendations 8.9 (skip invariance, BR-3)"""
    base = design_example_ratings(with_skip=False)
    extra = [rated(300, S, (SF, ACT)), rated(301, S, (HOR,)), rated(302, S, ())]
    without = rank_personal(base, _example_a_candidates(), _EXAMPLE_A_LISTS)
    with_skips = rank_personal([*base, *extra], _example_a_candidates(), _EXAMPLE_A_LISTS)
    assert with_skips == without


def test_req_8_9_a_recent_skip_does_not_displace_a_seed() -> None:
    """taste-profile-and-recommendations 8.9 (a skip is not a seed and cannot change S)"""
    base = design_example_ratings(with_skip=False)
    newer_skip = rated(400, S, (SF,), day=10_000)
    assert select_seeds([*base, newer_skip]) == select_seeds(base)


# --- Ordering, limit, determinism ----------------------------------------------------------


def test_req_8_1_equal_scores_are_ordered_by_ascending_movie_id() -> None:
    """taste-profile-and-recommendations 8.1 (D-34)"""
    candidates = [_cand(7, SF), _cand(3, SF), _cand(5, SF)]
    assert _ids(rank_personal([], candidates, {})) == [3, 5, 7]


def test_req_8_1_score_is_rounded_to_six_decimals() -> None:
    """taste-profile-and-recommendations 8.1 (D-34: P rounded to 6 decimals)"""
    # a = 1/6 has no finite decimal form, so the unrounded score has many digits.
    ratings = [rated(1, D, (HOR,)), rated(2, D, (HOR,))]  # A = -4/3, a = 1/6
    result = rank_personal(ratings, [_cand(9, HOR, COM)], {})
    assert result[0].score == round(0.6 * (1 / 6 + 0.5) / 2, 6)


def test_req_8_1_returns_at_most_ten() -> None:
    """taste-profile-and-recommendations 8.1 ([10] recommendations)"""
    candidates = [_cand(i, SF) for i in range(1, 26)]
    result = rank_personal([], candidates, {})
    assert _ids(result) == list(range(1, 11))


def test_req_8_1_result_limit_cannot_be_overridden() -> None:
    """taste-profile-and-recommendations 8.1 ([10] recommendations)"""
    candidates = [_cand(i, SF) for i in range(1, 40)]
    assert len(rank_personal([], candidates, {})) == 10
    with pytest.raises(TypeError):
        rank_personal([], candidates, {}, limit=30)  # type: ignore[call-arg]


def test_req_8_1_equal_after_rounding_orders_by_id_not_by_raw_score() -> None:
    """taste-profile-and-recommendations 8.1 (D-34: P rounded to 6 decimals, then ID)

    Genre A has 1,000 `like` Ratings and genre B has 1,001. The raw scores are about
    0.4498501498501498 (A) and 0.4498502994011976 (B); both round to 0.449850. Candidate 3001
    (genre A) has the lower raw score but the lower ID, so it comes first.
    """
    genre_a, genre_b = 10, 11
    ratings = [rated(i, K, (genre_a,)) for i in range(1, 1001)]
    ratings += [rated(i, K, (genre_b,)) for i in range(1001, 2002)]
    candidates = [_cand(3002, genre_b), _cand(3001, genre_a)]
    result = rank_personal(ratings, candidates, {})
    assert [m.score for m in result] == [0.449850, 0.449850]
    assert _ids(result) == [3001, 3002]


def test_req_8_7_fewer_than_ten_eligible_returns_all_of_them() -> None:
    """taste-profile-and-recommendations 8.7"""
    assert _ids(rank_personal([], [_cand(2, SF), _cand(1, SF)], {})) == [1, 2]


def test_req_8_7_empty_pool_returns_an_empty_list() -> None:
    """taste-profile-and-recommendations 8.7"""
    assert rank_personal(design_example_ratings(), [], _EXAMPLE_A_LISTS) == []


def test_req_8_3_same_inputs_give_the_same_order_whatever_the_input_order() -> None:
    """taste-profile-and-recommendations 8.3"""
    ratings = design_example_ratings()
    candidates = [_cand(i, *g) for i, g in zip(range(101, 121), _genre_cycle(), strict=False)]
    lists = {1: list(range(101, 111)), 2: [105, 104], 9: [101, 120], 6: [110, 111]}
    expected = rank_personal(ratings, candidates, lists)
    rng = random.Random(7)  # noqa: S311 - seeded, so the test itself is deterministic
    for _ in range(25):
        shuffled_ratings = rng.sample(ratings, len(ratings))
        shuffled_candidates = rng.sample(candidates, len(candidates))
        assert rank_personal(shuffled_ratings, shuffled_candidates, lists) == expected


def _genre_cycle() -> list[tuple[int, ...]]:
    options: list[tuple[int, ...]] = [(SF,), (ACT, DRA), (HOR,), (COM, SF), (), (SF, ACT, HOR)]
    return [options[i % len(options)] for i in range(20)]


def test_req_8_3_duplicate_candidates_are_merged_in_any_order() -> None:
    """taste-profile-and-recommendations 8.3"""
    one = [_cand(5, SF), _cand(5, HOR)]
    two = [_cand(5, HOR), _cand(5, SF)]
    assert rank_personal([], one, {}) == rank_personal([], two, {})
    assert _ids(rank_personal([], one, {})) == [5]


def test_req_8_3_repeated_calls_return_equal_results() -> None:
    """taste-profile-and-recommendations 8.3"""
    args = (design_example_ratings(), _example_a_candidates(), _EXAMPLE_A_LISTS)
    assert rank_personal(*args) == rank_personal(*args)
