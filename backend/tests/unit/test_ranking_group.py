"""ranking.group: scores, ranking and the verified examples of design section 4 (D-21 to D-24)."""

import ast
import random
from pathlib import Path

import pytest

import app.ranking.group as group_module
from app.ranking.group import (
    MAX_RANKED_MOVIES,
    Inspiration,
    ParticipantInput,
    RankedResult,
    group_score,
    participant_score,
    rank_group,
    session_score,
)
from app.ranking.personal import Candidate
from app.ranking.taste import genre_affinities
from tests.unit.ranking_examples import (
    ACT,
    COM,
    DRA,
    HOR,
    SF,
    L,
    S,
    design_example_ratings,
    rated,
)

M, A, B, C, D = 100, 101, 102, 103, 104  # synthetic Movie IDs of design example 4.1


def _cand(movie_id: int, *genres: int) -> Candidate:
    return Candidate(movie_id, frozenset(genres))


def _shown(actual: float, text: str) -> None:
    """Compare with a value as printed in the design: within half a unit of its last decimal."""
    decimals = len(text.split(".")[1]) if "." in text else 0
    assert abs(actual - float(text)) <= 0.5 * 10**-decimals, f"{actual} is not {text}"


def _example_candidates() -> list[Candidate]:
    return [_cand(A, SF, ACT), _cand(B, COM, DRA), _cand(C, COM), _cand(D, DRA, SF)]


def _dana(taste: dict[int, float] | None = None) -> ParticipantInput:
    """Registered, initialized, Preferred Genre Comedy."""
    affinities = genre_affinities(design_example_ratings()) if taste is None else taste
    return ParticipantInput(1, (), COM, affinities)


def _eli() -> ParticipantInput:
    """Registered, not initialized, one Inspiration Movie M (SF, Act) whose list holds A."""
    return ParticipantInput(2, (Inspiration(_cand(M, SF, ACT), frozenset({A})),), None, None)


def _gal(genre_id: int = DRA) -> ParticipantInput:
    """Guest with a Preferred Genre."""
    return ParticipantInput(3, (), genre_id, None)


def _pref(
    participant_id: int, genre_id: int, taste: dict[int, float] | None = None
) -> ParticipantInput:
    return ParticipantInput(participant_id, (), genre_id, taste)


def _scores(participants: list[ParticipantInput], candidate: Candidate) -> list[float]:
    return [participant_score(p, candidate) for p in participants]


def _by_id(result: list[RankedResult]) -> dict[int, float]:
    return {r.movie_id: r.score for r in result}


# --- Worked example 4.1 --------------------------------------------------------------------
def test_req_2_2_example_4_1_participant_scores() -> None:
    """group-recommendations-and-voting 2.2, 2.3, 2.4 (design 4.1 table, u of each Participant)"""
    dana_taste = {A: "0.725", B: "0.583", C: "0.417", D: "0.800"}
    dana_u = {A: "0.2175", B: "0.875", C: "0.825", D: "0.240"}
    eli_u = {A: "1.000", B: "0", C: "0", D: "0.167"}
    gal_u = {A: "0", B: "1", C: "0", D: "1"}
    dana, eli, gal = _dana(), _eli(), _gal()
    for candidate in _example_candidates():
        i = candidate.movie_id
        _shown(participant_score(dana, candidate), dana_u[i])
        _shown(participant_score(eli, candidate), eli_u[i])
        _shown(participant_score(gal, candidate), gal_u[i])
        _shown(
            (participant_score(dana, candidate) - 0.7 * session_score(dana, candidate)) / 0.3,
            dana_taste[i],
        )


def test_req_2_2_example_4_1_group_scores_and_order() -> None:
    """group-recommendations-and-voting 2.2, 2.3, 2.4 (design 4.1: mean, min, G, Match score)"""
    participants = [_dana(), _eli(), _gal()]
    mean = {A: "0.4058", B: "0.6250", C: "0.2750", D: "0.4689"}
    minimum = {A: "0", B: "0", C: "0", D: "0.1667"}
    expected_g = {A: "0.3247", B: "0.5000", C: "0.2200", D: "0.4084"}
    match_score = {A: 32, B: 50, C: 22, D: 41}
    for candidate in _example_candidates():
        scores = _scores(participants, candidate)
        _shown(sum(scores) / len(scores), mean[candidate.movie_id])
        _shown(min(scores), minimum[candidate.movie_id])
        _shown(group_score(scores), expected_g[candidate.movie_id])
    result = rank_group(_example_candidates(), participants)
    assert [r.movie_id for r in result] == [B, D, A, C]
    assert [r.rank for r in result] == [1, 2, 3, 4]
    for r in result:
        _shown(r.score, expected_g[r.movie_id])
        assert round(100 * r.score) == match_score[r.movie_id]


def test_req_2_4_example_4_1_without_the_guest() -> None:
    """group-recommendations-and-voting 2.4 (design 4.1: the same Room without Gal)"""
    participants = [_dana(), _eli()]
    expected_g = {A: "0.5305", B: "0.3500", C: "0.3300", D: "0.1960"}
    result = rank_group(_example_candidates(), participants)
    assert [r.movie_id for r in result] == [A, B, C, D]
    for r in result:
        _shown(r.score, expected_g[r.movie_id])
    a_scores = _scores(participants, _cand(A, SF, ACT))
    _shown(sum(a_scores) / 2, "0.6088")
    _shown(min(a_scores), "0.2175")
    d_scores = _scores(participants, _cand(D, DRA, SF))
    _shown(sum(d_scores) / 2, "0.2033")
    _shown(min(d_scores), "0.1667")


def test_req_2_4_guest_affects_the_result_through_the_session_preference_alone() -> None:
    """group-recommendations-and-voting 2.4 (design 4.1: Gal moves B to first, D to second)"""
    gal = _gal()
    for candidate in _example_candidates():
        has_drama = DRA in candidate.genre_ids
        assert participant_score(gal, candidate) == (1.0 if has_drama else 0.0)
    without = [r.movie_id for r in rank_group(_example_candidates(), [_dana(), _eli()])]
    with_gal = [r.movie_id for r in rank_group(_example_candidates(), [_dana(), _eli(), gal])]
    assert without == [A, B, C, D]
    assert with_gal == [B, D, A, C]


def test_req_2_3_current_preferences_come_first() -> None:
    """group-recommendations-and-voting 2.3 (design 4.1 and 4.4: taste cannot override a genre)"""
    dana = _dana()
    c, d = _cand(C, COM), _cand(D, DRA, SF)
    taste_only_c = (participant_score(dana, c) - 0.7) / 0.3
    taste_only_d = participant_score(dana, d) / 0.3
    assert taste_only_d > taste_only_c  # her taste prefers D (0.80) over C (0.417) ...
    _shown(participant_score(dana, c), "0.825")  # ... but her Comedy preference wins
    _shown(participant_score(dana, d), "0.240")
    assert participant_score(dana, c) > participant_score(dana, d)


def test_req_2_3_best_taste_cannot_beat_a_genre_match_with_the_worst_taste() -> None:
    """group-recommendations-and-voting 2.3 (design 4.4: delta Sess 1 always beats delta T < 1)"""
    participant = _pref(1, 1, {1: 0.001, 2: 0.999})
    matching = participant_score(participant, _cand(1, 1))
    other = participant_score(participant, _cand(2, 2))
    assert matching > other


# --- Worked examples 4.2 and 4.3 -----------------------------------------------------------
def test_req_2_2_example_4_2_what_the_minimum_term_does() -> None:
    """group-recommendations-and-voting 2.2 (design 4.2: G of the five cases)"""
    p = group_score([1.0, 0.0])
    r = group_score([0.9, 0.2])
    q = group_score([0.5, 0.5])
    s = group_score([1.0, 1.0, 0.0])
    t = group_score([0.4, 0.4, 0.4])
    _shown(p, "0.400")
    _shown(r, "0.480")
    _shown(q, "0.500")
    _shown(s, "0.533")
    _shown(t, "0.400")
    assert q > r > p  # compromise, although R has the highest mean
    assert s > t  # majority, because the mean keeps 80% of the weight


def test_req_2_2_example_4_3_two_inspiration_movies_count_the_better_match() -> None:
    """group-recommendations-and-voting 2.2 (design 4.3: Sess is the maximum over Movies)"""
    m = Inspiration(_cand(M, SF, ACT), frozenset())
    n = Inspiration(_cand(101, COM), frozenset())
    candidate = _cand(C, COM)  # in neither similarity list
    both = ParticipantInput(1, (m, n), None, None)
    assert session_score(ParticipantInput(1, (m,), None, None), candidate) == 0.0
    assert session_score(ParticipantInput(1, (n,), None, None), candidate) == 0.5
    assert session_score(both, candidate) == 0.5
    assert session_score(ParticipantInput(1, (n, m), None, None), candidate) == 0.5


# --- 2.2 to 2.5 ----------------------------------------------------------------------------
def test_req_2_2_each_participant_changes_the_result() -> None:
    """group-recommendations-and-voting 2.2 (every Participant's input is in every score)"""
    everyone = [_dana(), _eli(), _gal()]
    full = _by_id(rank_group(_example_candidates(), everyone))
    for left_out in everyone:
        rest = [p for p in everyone if p is not left_out]
        smaller = _by_id(rank_group(_example_candidates(), rest))
        for movie_id, score in full.items():
            assert smaller[movie_id] != score, (left_out.participant_id, movie_id)


def test_req_2_3_initialized_taste_is_included_with_weight_0_3() -> None:
    """group-recommendations-and-voting 2.3 (u = 0.7 Sess + 0.3 T, also for an empty mapping)"""
    candidate = _cand(1, 7)
    with_taste = _pref(1, 7, {7: 0.2})
    assert participant_score(with_taste, candidate) == pytest.approx(0.7 + 0.3 * 0.2)
    # An empty mapping is an initialized profile: every affinity is the neutral 0.5.
    assert participant_score(_pref(1, 7, {}), candidate) == pytest.approx(0.7 + 0.3 * 0.5)


def test_req_2_4_no_taste_profile_means_the_session_score_alone() -> None:
    """group-recommendations-and-voting 2.4 (u = Sess when taste is None)"""
    candidate = _cand(1, 7)
    assert participant_score(_pref(1, 7, None), candidate) == 1.0
    assert participant_score(_pref(1, 8, None), candidate) == 0.0
    inspired = ParticipantInput(1, (Inspiration(_cand(M, 7, 8), frozenset({1})),), None, None)
    assert participant_score(inspired, candidate) == session_score(inspired, candidate) == 0.75


def test_req_2_5_a_guests_preferred_genre_changes_the_score() -> None:
    """group-recommendations-and-voting 2.5 (Drama -> Comedy: exactly-one-genre candidates move)"""
    dana, eli = _dana(), _eli()
    drama = _by_id(rank_group(_example_candidates(), [dana, eli, _gal(DRA)]))
    comedy = _by_id(rank_group(_example_candidates(), [dana, eli, _gal(COM)]))
    minimum_change = 0.8 / 3 - 1e-9  # at least 0.8 / n for n = 3 Participants
    assert abs(drama[C] - comedy[C]) >= minimum_change  # Comedy only
    assert abs(drama[D] - comedy[D]) >= minimum_change  # Drama only
    assert drama[A] == comedy[A]  # neither genre
    assert drama[B] == comedy[B]  # both genres


# --- 2.6 skip ------------------------------------------------------------------------------
def test_req_2_6_skip_ratings_do_not_change_the_group_ranking() -> None:
    """group-recommendations-and-voting 2.6 (real genre_affinities, with and without skip)"""
    base = design_example_ratings(with_skip=False)
    # The skipped Movies carry genres that the candidates have, so a counted skip would show.
    skips = [rated(11, S, (SF, COM)), rated(12, S, (DRA,)), rated(13, S, (SF, ACT, HOR))]
    without_skip = genre_affinities(base)
    with_skip = genre_affinities(base + skips)
    assert with_skip == without_skip

    candidates = _example_candidates() + [_cand(105, HOR)]

    def ranking(taste: dict[int, float]) -> list[tuple[int, int, float]]:
        result = rank_group(candidates, [_dana(taste), _eli(), _gal()])
        return [(r.rank, r.movie_id, r.score) for r in result]

    assert ranking(with_skip) == ranking(without_skip)

    # The comparison is not vacuous: a different Rating set does change the scores.
    changed = genre_affinities([r for r in base if r.movie_id != 3] + [rated(3, L, (SF,))])
    assert ranking(changed) != ranking(without_skip)


# --- 2.7 to 2.11 ---------------------------------------------------------------------------
def test_req_2_7_identical_inputs_give_identical_results_in_any_order() -> None:
    """group-recommendations-and-voting 2.7 (shuffled candidates and Participants)"""
    participants = [_dana(), _eli(), _gal()]
    expected = rank_group(_example_candidates(), participants)
    rng = random.Random(7)  # noqa: S311 - a seeded shuffle, not a security use
    for _ in range(20):
        shuffled_candidates = _example_candidates()
        shuffled_participants = list(participants)
        rng.shuffle(shuffled_candidates)
        rng.shuffle(shuffled_participants)
        assert rank_group(shuffled_candidates, shuffled_participants) == expected
    assert rank_group(_example_candidates(), participants) == expected


def test_req_2_7_equal_scores_are_ordered_by_ascending_movie_id() -> None:
    """group-recommendations-and-voting 2.7 (D-34)"""
    candidates = [_cand(7, COM), _cand(3, COM), _cand(5, COM), _cand(9, DRA)]
    result = rank_group(candidates, [_pref(1, COM)])
    assert [r.movie_id for r in result] == [3, 5, 7, 9]


def test_req_2_7_the_order_uses_the_score_rounded_to_six_decimals() -> None:
    """group-recommendations-and-voting 2.7 (scores equal after rounding tie on Movie ID)"""
    taste = {1: 0.5, 2: 0.5000000001}  # T differs by 1e-10, far below 6 decimals
    candidates = [_cand(9, 2), _cand(2, 1)]
    result = rank_group(candidates, [_pref(1, 3, taste)])
    assert [r.movie_id for r in result] == [2, 9]
    assert result[0].score == result[1].score


def test_req_2_8_at_most_five_ranked_movies() -> None:
    """group-recommendations-and-voting 2.8"""
    assert MAX_RANKED_MOVIES == 5
    participants = [_pref(1, COM)]
    many = [_cand(i, COM) for i in range(1, 9)]
    assert len(rank_group(many, participants)) == 5
    assert len(rank_group(many[:3], participants)) == 3
    assert len(rank_group(many, participants, limit=2)) == 2


def test_req_2_9_the_module_imports_only_pure_ranking_code() -> None:
    """group-recommendations-and-voting 2.9 (static check of the imports of ranking.group)"""
    tree = ast.parse(Path(group_module.__file__ or "").read_text(encoding="utf-8"))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "relative imports are not allowed"
            imported.add(node.module or "")
    allowed = {"collections.abc", "dataclasses", "app.ranking.personal", "app.ranking.taste"}
    assert imported <= allowed, imported - allowed
    forbidden = ("app.providers", "app.models", "app.services", "app.core", "app.api")
    forbidden += ("httpx", "sqlalchemy", "datetime", "time", "random", "socket", "os")
    for name in imported:
        assert not name.startswith(forbidden), name


def test_req_2_10_ranks_are_consecutive_from_one() -> None:
    """group-recommendations-and-voting 2.10"""
    candidates = [_cand(i, COM) for i in (4, 2, 9, 1, 7, 3)]
    result = rank_group(candidates, [_pref(1, COM)])
    assert [r.rank for r in result] == [1, 2, 3, 4, 5]
    assert [r.rank for r in rank_group(candidates[:2], [_pref(1, COM)])] == [1, 2]


def test_req_2_11_each_movie_appears_once() -> None:
    """group-recommendations-and-voting 2.11 (D-91: duplicates merge, genres are united)"""
    duplicated = [_cand(1, SF), _cand(2, COM), _cand(1, ACT)]
    result = rank_group(duplicated, [_pref(1, ACT)])
    assert sorted(r.movie_id for r in result) == [1, 2]
    merged = rank_group([_cand(1, SF, ACT), _cand(2, COM)], [_pref(1, ACT)])
    assert result == merged
    assert rank_group(list(reversed(duplicated)), [_pref(1, ACT)]) == merged


# --- Input contract (D-90, D-91), no criterion of its own ------------------------------------
def test_participant_input_rejects_an_invalid_session_preference() -> None:
    """BR-6, D-90: one or two Inspiration Movies, or a Preferred Genre, never both or neither"""
    inspiration = Inspiration(_cand(M, SF), frozenset())
    ParticipantInput(1, (inspiration,), None, None)
    ParticipantInput(1, (inspiration, inspiration), None, None)
    ParticipantInput(1, (), COM, None)
    for inspirations, genre in [
        ((), None),
        ((inspiration, inspiration, inspiration), None),
        ((inspiration,), COM),
    ]:
        with pytest.raises(ValueError):
            ParticipantInput(1, inspirations, genre, None)


def test_rank_group_rejects_no_participants_and_duplicate_participant_ids() -> None:
    """D-90: a backstop, so that no Participant is silently ignored (BR-7)"""
    with pytest.raises(ValueError):
        rank_group([_cand(1, COM)], [])
    with pytest.raises(ValueError):
        rank_group([_cand(1, COM)], [_pref(1, COM), _pref(1, DRA)])
    with pytest.raises(ValueError):
        group_score([])


def test_rank_group_returns_an_empty_list_without_candidates() -> None:
    """design 3.4: no candidates give an empty result, the service reports it"""
    assert rank_group([], [_pref(1, COM)]) == []
