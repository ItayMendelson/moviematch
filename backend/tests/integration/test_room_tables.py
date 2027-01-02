"""Rules of the Room tables (`movie-night-rooms` task 1.1): keys, CHECKs and cascades.

The migrated database is used through the application's own engine, so foreign keys are on.
No test here cites a criterion: the database gives only part of each (for example "at most one
Host" but not "exactly one", or a duplicate Movie rejected but not the 400 response).
"""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime

import pytest
from sqlalchemy import Connection, Engine, func, insert, select
from sqlalchemy.exc import IntegrityError

from app.models import InspirationMovie, Participant, Room, SessionPreference, User

NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
FAKE_HASH = "not-a-real-argon2-hash"


def _room(conn: Connection, code: str = "AAAAAA", state: str = "collecting") -> int:
    result = conn.execute(
        insert(Room).values(code=code, state=state, created_at=NOW, last_activity_at=NOW)
    )
    return int(result.inserted_primary_key[0])


def _user(conn: Connection, email: str = "ada@example.test") -> int:
    result = conn.execute(
        insert(User).values(
            email=email, display_name="Ada", password_hash=FAKE_HASH, created_at=NOW
        )
    )
    return int(result.inserted_primary_key[0])


def _participant(
    conn: Connection,
    room_id: int,
    *,
    user_id: int | None = None,
    name: str = "Ada",
    token_hash: str | None = None,
    is_host: bool = False,
) -> int:
    result = conn.execute(
        insert(Participant).values(
            room_id=room_id,
            user_id=user_id,
            display_name=name,
            guest_token_hash=token_hash,
            is_host=is_host,
            joined_at=NOW,
        )
    )
    return int(result.inserted_primary_key[0])


def _preference(conn: Connection, participant_id: int, genre_id: int | None = None) -> None:
    conn.execute(
        insert(SessionPreference).values(
            participant_id=participant_id, preferred_genre_id=genre_id, submitted_at=NOW
        )
    )


def _inspiration(conn: Connection, participant_id: int, position: int, movie_id: int) -> None:
    conn.execute(
        insert(InspirationMovie).values(
            participant_id=participant_id, position=position, movie_id=movie_id
        )
    )


def _count(conn: Connection, model: type) -> int:
    return int(conn.scalar(select(func.count()).select_from(model)) or 0)


@contextmanager
def _rejected(engine: Engine) -> Iterator[Connection]:
    """A transaction whose statements must end in an IntegrityError."""
    with pytest.raises(IntegrityError), engine.begin() as conn:
        yield conn


# --- rooms ---------------------------------------------------------------------------------


def test_a_room_code_is_unique(engine: Engine) -> None:
    with engine.begin() as conn:
        _room(conn, "7KQ2MX")
    with _rejected(engine) as conn:
        _room(conn, "7KQ2MX")


def test_a_new_room_has_version_1_when_none_is_given(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        assert conn.scalar(select(Room.version).where(Room.id == room_id)) == 1  # D-94


@pytest.mark.parametrize("state", ["collecting", "voting", "awaiting_host_choice", "closed"])
def test_the_four_room_states_are_accepted(engine: Engine, state: str) -> None:
    with engine.begin() as conn:
        _room(conn, state=state)
        assert _count(conn, Room) == 1


@pytest.mark.parametrize("state", ["open", "Collecting", "", "expired"])
def test_any_other_room_state_is_rejected(engine: Engine, state: str) -> None:
    with _rejected(engine) as conn:
        _room(conn, state=state)


# --- participants --------------------------------------------------------------------------


def test_a_second_host_in_one_room_is_rejected(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        _participant(conn, room_id, user_id=_user(conn), is_host=True)
    with _rejected(engine) as conn:
        _participant(conn, room_id, name="Bo", token_hash="a" * 64, is_host=True)


def test_each_room_can_have_its_own_host_and_any_number_of_non_hosts(engine: Engine) -> None:
    with engine.begin() as conn:
        first, second = _room(conn, "AAAAAA"), _room(conn, "BBBBBB")
        _participant(conn, first, user_id=_user(conn), is_host=True)
        _participant(conn, second, user_id=_user(conn, "bo@example.test"), is_host=True)
        for i in range(3):
            _participant(conn, first, name=f"Guest {i}", token_hash=f"{i}" * 64)
        assert _count(conn, Participant) == 5


def test_a_user_joins_a_room_only_once(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        user_id = _user(conn)
        _participant(conn, room_id, user_id=user_id)
    with _rejected(engine) as conn:
        _participant(conn, room_id, user_id=user_id, name="Ada again")


def test_a_user_can_join_two_rooms_and_guests_have_no_user_id(engine: Engine) -> None:
    with engine.begin() as conn:
        first, second = _room(conn, "AAAAAA"), _room(conn, "BBBBBB")
        user_id = _user(conn)
        _participant(conn, first, user_id=user_id)
        _participant(conn, second, user_id=user_id)
        _participant(conn, first, name="Gal", token_hash="1" * 64)
        _participant(conn, first, name="Noa", token_hash="2" * 64)  # two Guests, both user_id null
        assert _count(conn, Participant) == 4


def test_a_guest_token_hash_is_unique(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        _participant(conn, room_id, name="Gal", token_hash="f" * 64)
    with _rejected(engine) as conn:
        _participant(conn, room_id, name="Noa", token_hash="f" * 64)


@pytest.mark.parametrize("name", ["", "x" * 41])
def test_a_display_name_must_have_1_to_40_characters(engine: Engine, name: str) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
    with _rejected(engine) as conn:
        _participant(conn, room_id, name=name)


@pytest.mark.parametrize("name", ["G", "x" * 40])
def test_display_names_of_1_and_40_characters_are_accepted(engine: Engine, name: str) -> None:
    with engine.begin() as conn:
        _participant(conn, _room(conn), name=name)
        assert _count(conn, Participant) == 1


def test_a_participant_needs_an_existing_room(engine: Engine) -> None:
    with _rejected(engine) as conn:
        _participant(conn, 999)


# --- session preferences and inspiration movies --------------------------------------------


def test_a_participant_has_one_session_preference(engine: Engine) -> None:
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))
        _preference(conn, participant_id, genre_id=35)
    with _rejected(engine) as conn:
        _preference(conn, participant_id)


def test_a_session_preference_needs_an_existing_participant(engine: Engine) -> None:
    with _rejected(engine) as conn:
        _preference(conn, 999)


def test_positions_1_and_2_are_accepted(engine: Engine) -> None:
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))
        _preference(conn, participant_id)
        _inspiration(conn, participant_id, 1, 603)
        _inspiration(conn, participant_id, 2, 27205)
        assert _count(conn, InspirationMovie) == 2


@pytest.mark.parametrize("position", [0, 3, -1])
def test_any_other_position_is_rejected(engine: Engine, position: int) -> None:
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))
        _preference(conn, participant_id)
    with _rejected(engine) as conn:
        _inspiration(conn, participant_id, position, 603)


def test_the_same_position_twice_is_rejected(engine: Engine) -> None:
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))
        _preference(conn, participant_id)
        _inspiration(conn, participant_id, 1, 603)
    with _rejected(engine) as conn:
        _inspiration(conn, participant_id, 1, 27205)


def test_the_same_movie_twice_for_one_participant_is_rejected(engine: Engine) -> None:
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))
        _preference(conn, participant_id)
        _inspiration(conn, participant_id, 1, 603)
    with _rejected(engine) as conn:
        _inspiration(conn, participant_id, 2, 603)


def test_two_participants_can_pick_the_same_movie(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        first = _participant(conn, room_id, name="Ada")
        second = _participant(conn, room_id, name="Bo", token_hash="b" * 64)
        for participant_id in (first, second):
            _preference(conn, participant_id)
            _inspiration(conn, participant_id, 1, 603)
        assert _count(conn, InspirationMovie) == 2


def test_an_inspiration_movie_needs_a_session_preference(engine: Engine) -> None:
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))  # no Session Preference row
    with _rejected(engine) as conn:
        _inspiration(conn, participant_id, 1, 603)


def test_movie_and_genre_ids_need_no_row_in_the_catalog(engine: Engine) -> None:
    """No foreign key: a purged `movies` row never deletes Room data (catalog.py)."""
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))
        _preference(conn, participant_id, genre_id=424242)
        _inspiration(conn, participant_id, 1, 434343)
        assert _count(conn, InspirationMovie) == 1


def test_deleting_a_session_preference_deletes_its_inspiration_movies(engine: Engine) -> None:
    with engine.begin() as conn:
        participant_id = _participant(conn, _room(conn))
        _preference(conn, participant_id)
        _inspiration(conn, participant_id, 1, 603)
        conn.execute(SessionPreference.__table__.delete())
        assert _count(conn, InspirationMovie) == 0
        assert _count(conn, Participant) == 1


# --- cascades and user deletion ------------------------------------------------------------


def _fill_room(conn: Connection, code: str, email: str) -> int:
    room_id = _room(conn, code)
    host = _participant(conn, room_id, user_id=_user(conn, email), is_host=True)
    guest = _participant(conn, room_id, name="Gal", token_hash=code.lower() * 10 + "0000")
    _preference(conn, host)
    _inspiration(conn, host, 1, 603)
    _inspiration(conn, host, 2, 27205)
    _preference(conn, guest, genre_id=35)
    return room_id


def test_deleting_a_room_removes_all_its_rows_and_only_its_rows(engine: Engine) -> None:
    with engine.begin() as conn:
        doomed = _fill_room(conn, "AAAAAA", "ada@example.test")
        kept = _fill_room(conn, "BBBBBB", "bo@example.test")
        assert [_count(conn, m) for m in (Participant, SessionPreference, InspirationMovie)] == [
            4,
            4,
            4,
        ]

    with engine.begin() as conn:
        conn.execute(Room.__table__.delete().where(Room.id == doomed))

    with engine.connect() as conn:
        assert conn.scalars(select(Room.code)).all() == ["BBBBBB"]
        assert _count(conn, Participant) == 2
        assert _count(conn, SessionPreference) == 2
        assert _count(conn, InspirationMovie) == 2
        assert conn.scalars(select(Participant.room_id).distinct()).all() == [kept]
        assert _count(conn, User) == 2  # the users themselves are not Room data


def test_deleting_a_user_who_is_still_a_participant_fails_and_changes_nothing(
    engine: Engine,
) -> None:
    """D-93: participants.user_id has no ON DELETE action, so handle_account_deleted runs first."""
    with engine.begin() as conn:
        room_id = _room(conn)
        user_id = _user(conn)
        _participant(conn, room_id, user_id=user_id, is_host=True)

    with _rejected(engine) as conn:
        conn.execute(User.__table__.delete().where(User.id == user_id))

    with engine.connect() as conn:
        assert _count(conn, User) == 1
        assert _count(conn, Participant) == 1
        assert _count(conn, Room) == 1


def test_a_user_can_be_deleted_once_they_are_no_longer_a_participant(engine: Engine) -> None:
    with engine.begin() as conn:
        room_id = _room(conn)
        user_id = _user(conn)
        _participant(conn, room_id, user_id=user_id)
        _user(conn, "bo@example.test")  # a user who never joined a Room

    with engine.begin() as conn:
        conn.execute(User.__table__.delete().where(User.email == "bo@example.test"))
        conn.execute(Participant.__table__.delete().where(Participant.user_id == user_id))
        conn.execute(User.__table__.delete().where(User.id == user_id))

    with engine.connect() as conn:
        assert _count(conn, User) == 0
        assert _count(conn, Room) == 1  # the Room stays; only the Participant was removed
