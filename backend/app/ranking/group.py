"""Group Recommendations: session score, participant score, group score and ranking.

design section 3.3 (D-21 to D-24, D-34), with the interface refined by D-92. Pure functions:
the provider lists `L(i)` and the Taste Profile affinities are passed in as data, so this module
never reaches a provider, database, network, clock or random source (2.9).
"""

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass

from app.ranking.personal import SCORE_DECIMALS, Candidate
from app.ranking.taste import taste_match

MAX_RANKED_MOVIES = 5  # [5], D-11, 2.8
MAX_INSPIRATION_MOVIES = 2  # BR-6
SIMILARITY_LIST_WEIGHT = 0.5  # D-21: weight of R_i(c) in sim_i(c)
GENRE_OVERLAP_WEIGHT = 0.5  # D-21: weight of J in sim_i(c)
SESSION_WEIGHT = 0.7  # D-22
TASTE_WEIGHT = 0.3  # D-22
MEAN_WEIGHT = 0.8  # D-23
MIN_WEIGHT = 0.2  # D-23


@dataclass(frozen=True)
class Inspiration:
    """An Inspiration Movie with its provider list L(i): the IDs of Movies similar to it."""

    movie: Candidate
    similar_ids: frozenset[int]


@dataclass(frozen=True)
class ParticipantInput:
    """One Participant's input to the ranking.

    `taste` is the result of `genre_affinities` when the Taste Profile is initialized, and
    `None` otherwise, including for every Guest (D-22). An empty mapping is an initialized
    profile whose Ratings have no genres: every affinity is then the neutral 0.5.
    """

    participant_id: int
    inspirations: tuple[Inspiration, ...]
    preferred_genre_id: int | None
    taste: Mapping[int, float] | None

    def __post_init__(self) -> None:
        # BR-6, D-90: one or two Inspiration Movies, or a Preferred Genre, never both. The
        # services validate with API error codes; this keeps a bug from ignoring an input (BR-7).
        count = len(self.inspirations)
        if self.preferred_genre_id is None:
            valid = 1 <= count <= MAX_INSPIRATION_MOVIES
        else:
            valid = count == 0
        if not valid:
            raise ValueError("a Session Preference is one or two Inspiration Movies or a genre")


@dataclass(frozen=True)
class RankedResult:
    """One entry of a Group Recommendation: rank from 1, Movie ID and G rounded to 6 decimals."""

    rank: int
    movie_id: int
    score: float


def _genre_overlap(first: Collection[int], second: Collection[int]) -> float:
    """Jaccard overlap J(X, Y); 0 when both sets are empty (D-21)."""
    union = set(first) | set(second)
    if not union:
        return 0.0
    return len(set(first) & set(second)) / len(union)


def _inspiration_similarity(inspiration: Inspiration, candidate: Candidate) -> float:
    """sim_i(c) = 0.5 * R_i(c) + 0.5 * J(genres(c), genres(i)) (D-21)."""
    in_list = 1.0 if candidate.movie_id in inspiration.similar_ids else 0.0
    overlap = _genre_overlap(candidate.genre_ids, inspiration.movie.genre_ids)
    return SIMILARITY_LIST_WEIGHT * in_list + GENRE_OVERLAP_WEIGHT * overlap


def session_score(participant: ParticipantInput, candidate: Candidate) -> float:
    """Sess_p(c) in [0, 1] (D-21, 2.2).

    The best of the Inspiration Movies counts, or 1 or 0 for a Preferred Genre.
    """
    if participant.preferred_genre_id is not None:
        return 1.0 if participant.preferred_genre_id in candidate.genre_ids else 0.0
    return max(_inspiration_similarity(i, candidate) for i in participant.inspirations)


def participant_score(participant: ParticipantInput, candidate: Candidate) -> float:
    """u_p(c) in [0, 1] (D-22, D-24): no rescaling per Participant.

    0.7 * Sess + 0.3 * T with an initialized Taste Profile (2.3), Sess alone otherwise (2.4).
    """
    session = session_score(participant, candidate)
    if participant.taste is None:
        return session
    taste = taste_match(candidate.genre_ids, participant.taste)
    return SESSION_WEIGHT * session + TASTE_WEIGHT * taste


def group_score(scores: Sequence[float]) -> float:
    """G(c) = 0.8 * mean + 0.2 * min of the Participant scores (D-23).

    The caller passes the scores in `participant_id` order, so the sum is reproducible.
    """
    if not scores:
        raise ValueError("a group score needs at least one Participant score")
    return MEAN_WEIGHT * (sum(scores) / len(scores)) + MIN_WEIGHT * min(scores)


def _merge_duplicates(candidates: Iterable[Candidate]) -> dict[int, frozenset[int]]:
    """Merge candidates with the same Movie ID, uniting their genres (2.11, D-91)."""
    merged: dict[int, frozenset[int]] = {}
    for candidate in candidates:
        merged[candidate.movie_id] = merged.get(candidate.movie_id, frozenset()) | (
            candidate.genre_ids
        )
    return merged


def rank_group(
    candidates: Iterable[Candidate],
    participants: Iterable[ParticipantInput],
    limit: int = MAX_RANKED_MOVIES,
) -> list[RankedResult]:
    """Return up to `limit` ([5], 2.8) Ranked Movies, best first, with ranks 1, 2, ... (2.10).

    The order is G rounded to 6 decimals, highest first, then ascending Movie ID (2.7, D-34).
    Each Movie appears once (2.11). No candidates give an empty list. At least one Participant
    is required, and Participant IDs must be unique (D-90).
    """
    ordered = sorted(participants, key=lambda p: p.participant_id)
    if not ordered:
        raise ValueError("a Group Recommendation needs at least one Participant")
    if len({p.participant_id for p in ordered}) != len(ordered):
        raise ValueError("Participant IDs must be unique")
    scored = []
    for movie_id, genre_ids in _merge_duplicates(candidates).items():
        candidate = Candidate(movie_id, genre_ids)
        scores = [participant_score(p, candidate) for p in ordered]
        scored.append((round(group_score(scores), SCORE_DECIMALS), movie_id))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [
        RankedResult(rank, movie_id, score)
        for rank, (score, movie_id) in enumerate(scored[:limit], start=1)
    ]
