"""Rules of the voting tables (`group-recommendations-and-voting` task 1): keys, CHECK, cascades.

The migrated database is used through the application's own engine, so foreign keys are on.
No test here cites a criterion: only the schema exists. It gives part of 4.1 (one Vote row per
Participant) and 5.1 to 5.3 (the columns), but none of their behavior. That a Vote's `room_id` is
the Room of its Participant is not checked by the database (D-97); `VotingService` does it.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime

import pytest
from sqlalchemy import Connection, Engine, func, insert, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import GroupRecommendation, Participant, RankedMovie, Room, Vote
from app.models.voting import MAX_RANKED_MOVIES
from app.ranking import group

NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)


def _room(conn: Connection, code: str = "AAAAAA", state: str = "voting") -> int:
    result = conn.execute(
        insert(Room).values(code=code, state=state, created_at=NOW, last_activity_at=NOW)
    )
    return int(result.inserted_primary_key[0])


def _participant(conn: Connection, room_id: int, name: str = "Ada", is_host: bool = False) -> int:
    result = conn.execute(
        insert(Participant).values(
            room_id=room_id,
            user_id=None,
            display_name=name,
            guest_token_hash=None,
            is_host=is_host,
            joined_at=NOW,
        )
    )
    return int(result.inserted_primary_key[0])


def _recommendation(conn: Connection, room_id: int) -> None:
    conn.execute(insert(GroupRecommendation).values(room_id=room_id, generated_at=NOW))


def _ranked(conn: Connection, room_id: int, rank: int, movie_id: int, score: float = 0.5) -> None:
    conn.execute(
        insert(RankedMovie).values(room_id=room_id, rank=rank, movie_id=movie_id, score=score)
    )


def _vote(conn: Connection, participant_id: int, room_id: int, movie_id: int) -> None:
    conn.execute(
        insert(Vote).values(
            participant_id=participant_id, room_id=room_id, movie_id=movie_id, cast_at=NOW
        )
    )


def _count(conn: Connection, model: type, **where: int) -> int:
    query = select(func.count()).select_from(model)
    for column, value in where.items():
        query = query.where(getattr(model, column) == value)
    return int(conn.scalar(query) or 0)


def _voting_room(
    conn: Connection, code: str, movies: tuple[int, ...] = (11, 12)
) -> tuple[int, int]:
    """A Room with a Participant, a Group Recommendation and Ranked Movies. Returns both IDs."""
    room_id = _room(conn, code)
    participant_id = _participant(conn, room_id, is_host=True)
    _recommendation(conn, room_id)
    for rank, movie_id in enumerate(movies, start=1):
        _ranked(conn, room_id, rank, movie_id)
    return room_id, participant_id


@contextmanager
def _rejected(engine: Engine) -> Iterator[Connection]:
    """A transaction whose statements must end in an IntegrityError."""
    with pytest.raises(IntegrityError), engine.begin() as conn:
        yield conn


# --- the voting columns of rooms ------------------------------------------------------------


def test_a_new_room_has_sql_null_in_all_three_voting_columns(engine: Engine) -> None:
    with engine.begin() as conn:
        _room(conn)
        row = conn.execute(
            text(
                "SELECT typeof(selected_movie_id), typeof(tied_movie_ids), "
                "typeof(frozen_vote_counts) FROM rooms"
            )
        ).one()
    assert tuple(row) == ("null", "null", "null")


def test_none_through_the_orm_is_sql_null_and_not_the_json_text_null(engine: Engine) -> None:
    """A plain JSON column would store the text 'null' (`none_as_null=True`, D-98)."""
    with Session(engine) as session:
        session.add(
            Room(
                code="BBBBBB",
                state="collecting",
                created_at=NOW,
                last_activity_at=NOW,
                selected_movie_id=None,
                tied_movie_ids=None,
                frozen_vote_counts=None,
            )
        )
        session.commit()
    with engine.connect() as conn:
        types = conn.execute(
            text("SELECT typeof(tied_movie_ids), typeof(frozen_vote_counts) FROM rooms")
        ).one()
        assert tuple(types) == ("null", "null")
        assert (
            conn.scalar(select(func.count()).select_from(Room).where(Room.tied_movie_ids.is_(None)))
            == 1
        )


def test_the_json_columns_keep_the_rank_order_and_read_back_string_keys(engine: Engine) -> None:
    """JSON object keys are strings, so the Movie IDs of `frozen_vote_counts` come back as str."""
    with Session(engine) as session:
        session.add(
            Room(
                code="CCCCCC",
                state="awaiting_host_choice",
                created_at=NOW,
                last_activity_at=NOW,
                selected_movie_id=603,
                tied_movie_ids=[30, 5, 17],
                frozen_vote_counts={"30": 2, "5": 2, "17": 2, "9": 0},
            )
        )
        session.commit()
    with Session(engine) as session:
        room = session.scalars(select(Room)).one()
        assert room.selected_movie_id == 603
        assert room.tied_movie_ids == [30, 5, 17]  # not sorted
        assert room.frozen_vote_counts == {"30": 2, "5": 2, "17": 2, "9": 0}
        assert all(isinstance(key, str) for key in room.frozen_vote_counts)


def test_the_voting_columns_accept_movie_ids_that_are_not_in_the_movies_table(
    engine: Engine,
) -> None:
    """No foreign key to `movies` (D-28): a purged Movie row never blocks or deletes a Room."""
    with engine.begin() as conn:
        room_id, participant_id = _voting_room(conn, "DDDDDD", movies=(987654, 987655))
        _vote(conn, participant_id, room_id, 987654)
        conn.execute(text("UPDATE rooms SET selected_movie_id = 987654"))
        assert conn.scalar(text("SELECT selected_movie_id FROM rooms")) == 987654
        assert conn.scalar(text("SELECT count(*) FROM movies")) == 0


# --- group_recommendations and ranked_movies ------------------------------------------------


def test_a_room_has_at_most_one_group_recommendation(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        _recommendation(conn, room_id)
    with _rejected(engine) as conn:
        _recommendation(conn, room_id)


def test_a_group_recommendation_needs_an_existing_room(engine: Engine) -> None:
    with _rejected(engine) as conn:
        _recommendation(conn, 999)


@pytest.mark.parametrize("rank", [1, 2, 3, 4, 5])
def test_ranks_1_to_5_are_accepted(engine: Engine, rank: int) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        _recommendation(conn, room_id)
        _ranked(conn, room_id, rank, 11)
        assert _count(conn, RankedMovie) == 1


@pytest.mark.parametrize("rank", [0, 6, -1])
def test_ranks_outside_1_to_5_are_rejected(engine: Engine, rank: int) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        _recommendation(conn, room_id)
    with _rejected(engine) as conn:
        _ranked(conn, room_id, rank, 11)


def test_the_rank_limit_in_the_models_equals_the_one_in_ranking() -> None:
    """Models must not import from `ranking`, so each keeps its own constant."""
    assert MAX_RANKED_MOVIES == group.MAX_RANKED_MOVIES


def test_a_rank_and_a_movie_can_appear_only_once_per_room(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id, _ = _voting_room(conn, "EEEEEE")
    with _rejected(engine) as conn:
        _ranked(conn, room_id, 1, 99)  # rank 1 is taken
    with _rejected(engine) as conn:
        _ranked(conn, room_id, 3, 11)  # Movie 11 is already ranked in this Room


def test_the_same_movie_can_be_ranked_in_two_rooms(engine: Engine) -> None:
    with engine.begin() as conn:
        _voting_room(conn, "FFFFFF")
        _voting_room(conn, "GGGGGG")
        assert _count(conn, RankedMovie) == 4


def test_a_ranked_movie_needs_a_group_recommendation(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
    with _rejected(engine) as conn:
        _ranked(conn, room_id, 1, 11)


def test_a_score_needs_a_value_and_keeps_six_decimals(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        _recommendation(conn, room_id)
        _ranked(conn, room_id, 1, 11, score=0.123457)
    with engine.connect() as conn:
        assert conn.scalar(select(RankedMovie.score)) == 0.123457
    with _rejected(engine) as conn:
        conn.execute(
            text(
                "INSERT INTO ranked_movies (room_id, rank, movie_id, score) "
                "VALUES (:r, 2, 12, NULL)"
            ),
            {"r": room_id},
        )


# --- votes ----------------------------------------------------------------------------------


def test_a_participant_has_one_vote_row_and_a_second_is_rejected(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id, participant_id = _voting_room(conn, "HHHHHH")
        _vote(conn, participant_id, room_id, 11)
    with _rejected(engine) as conn:
        _vote(conn, participant_id, room_id, 12)  # changing a Vote is an update, not a second row


def test_a_vote_must_be_for_a_ranked_movie_of_its_room(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id, participant_id = _voting_room(conn, "IIIIII", movies=(11, 12))
        _voting_room(conn, "JJJJJJ", movies=(11, 77))
    with _rejected(engine) as conn:
        _vote(conn, participant_id, room_id, 999)  # ranked nowhere
    with _rejected(engine) as conn:
        _vote(conn, participant_id, room_id, 77)  # ranked only in the other Room


def test_a_vote_needs_an_existing_participant_and_room(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id, _ = _voting_room(conn, "KKKKKK")
    with _rejected(engine) as conn:
        _vote(conn, 999, room_id, 11)
    with _rejected(engine) as conn:
        _vote(conn, 1, 999, 11)


def test_a_ranked_movie_with_votes_cannot_be_deleted_on_its_own(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id, participant_id = _voting_room(conn, "LLLLLL")
        _vote(conn, participant_id, room_id, 11)
    with _rejected(engine) as conn:
        conn.execute(RankedMovie.__table__.delete().where(RankedMovie.movie_id == 11))
    with _rejected(engine) as conn:
        conn.execute(GroupRecommendation.__table__.delete())  # would cascade to Ranked Movies


def test_a_ranked_movie_without_votes_can_be_deleted(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id, participant_id = _voting_room(conn, "MMMMMM")
        _vote(conn, participant_id, room_id, 11)
        conn.execute(RankedMovie.__table__.delete().where(RankedMovie.movie_id == 12))
        assert _count(conn, RankedMovie) == 1


# --- cascades -------------------------------------------------------------------------------


def test_deleting_a_room_removes_all_its_voting_rows_and_no_other_rooms(engine: Engine) -> None:
    with engine.begin() as conn:
        room_a, host_a = _voting_room(conn, "NNNNNN")
        guest_a = _participant(conn, room_a, "Gus")
        room_b, host_b = _voting_room(conn, "PPPPPP")
        _vote(conn, host_a, room_a, 11)
        _vote(conn, guest_a, room_a, 12)
        _vote(conn, host_b, room_b, 12)
        assert (
            _count(conn, GroupRecommendation),
            _count(conn, RankedMovie),
            _count(conn, Vote),
        ) == (
            2,
            4,
            3,
        )

    with engine.begin() as conn:
        conn.execute(Room.__table__.delete().where(Room.id == room_a))

    with engine.connect() as conn:
        for model in (GroupRecommendation, RankedMovie, Vote):
            assert _count(conn, model, room_id=room_a) == 0
        assert _count(conn, GroupRecommendation, room_id=room_b) == 1
        assert _count(conn, RankedMovie, room_id=room_b) == 2
        assert _count(conn, Vote, room_id=room_b) == 1
        assert _count(conn, Participant, room_id=room_b) == 1


def test_deleting_a_participant_removes_only_their_vote(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id, host_id = _voting_room(conn, "QQQQQQ")
        guest_id = _participant(conn, room_id, "Gus")
        _vote(conn, host_id, room_id, 11)
        _vote(conn, guest_id, room_id, 12)

    with engine.begin() as conn:
        conn.execute(Participant.__table__.delete().where(Participant.id == guest_id))

    with engine.connect() as conn:
        assert conn.scalars(select(Vote.participant_id)).all() == [host_id]
        assert _count(conn, RankedMovie) == 2
        assert _count(conn, GroupRecommendation) == 1
        assert _count(conn, Room) == 1
