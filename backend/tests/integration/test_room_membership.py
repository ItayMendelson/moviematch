"""Account deletion in Rooms (`movie-night-rooms` task 7, 5.5, 5.2; D-93, D-69).

Criteria: `taste-profile-and-recommendations` 3.4, 3.5, 3.7 and `group-recommendations-and-voting`
4.12. Real SQLite. Synthetic data only.
"""

from datetime import datetime

import pytest
from fastapi import FastAPI
from sqlalchemy import delete, select

from app.core.db import write_transaction
from app.models import Participant, Room, SessionPreference, User, UserSession, Vote
from app.services.room_membership_service import RoomMembershipService
from tests.conftest import START
from tests.expiry_support import FullRoom, add_full_room, room_exists, rows_of_room
from tests.room_support import add_user

STATES = ["collecting", "voting", "awaiting_host_choice", "closed"]
OPEN_STATES = STATES[:3]
SERVICE = RoomMembershipService()


def _set_voting_columns(app: FastAPI, room_id: int, state: str) -> None:
    with app.state.session_factory() as db, write_transaction(db):
        room = db.get(Room, room_id)
        assert room is not None
        room.state = state
        room.tied_movie_ids = [9101, 9102]
        room.selected_movie_id = 9101 if state == "closed" else None
        room.frozen_vote_counts = {"9101": 1, "9102": 1}


def _room(app: FastAPI, code: str, state: str, email: str) -> FullRoom:
    room = add_full_room(app, code, email)
    _set_voting_columns(app, room.room_id, state)
    return room


def _join_as_user(app: FastAPI, room: FullRoom, user_id: int) -> int:
    """A non-Host Registered Participant with a Session Preference and a Vote."""
    with app.state.session_factory() as db, write_transaction(db):
        participant = Participant(
            room_id=room.room_id,
            user_id=user_id,
            display_name="Bea",
            is_host=False,
            joined_at=START,
        )
        db.add(participant)
        db.flush()
        db.add(
            SessionPreference(
                participant_id=participant.id, preferred_genre_id=18, submitted_at=START
            )
        )
        db.add(
            Vote(participant_id=participant.id, room_id=room.room_id, movie_id=9102, cast_at=START)
        )
        return participant.id


def _host_user_id(app: FastAPI, room: FullRoom) -> int:
    with app.state.session_factory() as db:
        user_id = db.scalar(
            select(Participant.user_id).where(Participant.id == room.host.participant_id)
        )
        assert user_id is not None
        return user_id


def _delete(app: FastAPI, user_id: int) -> None:
    with app.state.session_factory() as db, write_transaction(db):
        SERVICE.handle_account_deleted(db, user_id)


def _room_values(app: FastAPI, room_id: int) -> tuple[int, datetime, str, object, object, object]:
    with app.state.session_factory() as db:
        r = db.get(Room, room_id)
        assert r is not None
        return (
            r.version,
            r.last_activity_at,
            r.state,
            r.tied_movie_ids,
            r.selected_movie_id,
            r.frozen_vote_counts,
        )


@pytest.mark.parametrize("state", OPEN_STATES)
def test_host_of_open_room_deletes_the_room(app: FastAPI, state: str) -> None:
    """movie-night-rooms 5.5: taste 3.5: the Host's Room goes with all its data (BR-20)."""
    room = _room(app, "AAAAAA", state, "host@example.test")
    _delete(app, _host_user_id(app, room))
    assert not room_exists(app, room.room_id)
    assert all(count == 0 for count in rows_of_room(app, room).values())


def test_host_of_closed_room_is_anonymized(app: FastAPI) -> None:
    """movie-night-rooms 5.5, taste 3.7: closed Room kept, Host is "Deleted user"."""
    room = _room(app, "AAAAAA", "closed", "host@example.test")
    before_rows = rows_of_room(app, room)
    before = _room_values(app, room.room_id)
    _delete(app, _host_user_id(app, room))
    assert rows_of_room(app, room) == before_rows
    after = _room_values(app, room.room_id)
    assert after[0] == before[0] + 1  # 5.5 polling shows the change
    assert after[1:] == before[1:]  # 5.2 not Activity; state and voting columns unchanged
    with app.state.session_factory() as db:
        host = db.get(Participant, room.host.participant_id)
        assert host is not None
        assert (host.user_id, host.display_name, host.is_host) == (None, "Deleted user", True)


@pytest.mark.parametrize("state", STATES)
def test_non_host_is_removed_with_preference_and_vote(app: FastAPI, state: str) -> None:
    """movie-night-rooms 5.5, taste 3.4, group 4.12: Participant, Vote go, rest stays."""
    room = _room(app, "AAAAAA", state, "host@example.test")
    user_id = add_user(app, "bea@example.test", "Bea")
    participant_id = _join_as_user(app, room, user_id)
    before = _room_values(app, room.room_id)
    _delete(app, user_id)
    with app.state.session_factory() as db:
        assert db.get(Participant, participant_id) is None
        assert db.get(SessionPreference, participant_id) is None
        assert db.get(Vote, participant_id) is None
        # the Host and the Guest, with their preferences and Votes, are untouched
        for pid in room.participant_ids:
            assert db.get(Participant, pid) is not None
            assert db.get(SessionPreference, pid) is not None
            assert db.get(Vote, pid) is not None
    after = _room_values(app, room.room_id)
    assert after[0] == before[0] + 1
    assert after[1:] == before[1:]  # last_activity_at, state, tied, selected, frozen counts


def test_host_in_one_room_and_participant_in_others(app: FastAPI) -> None:
    """movie-night-rooms 5.5, taste 3.4, 3.5, 3.7: each Room follows the user's role."""
    open_room = _room(app, "AAAAAA", "collecting", "host@example.test")
    user_id = _host_user_id(app, open_room)
    voting_room = _room(app, "BBBBBB", "voting", "other@example.test")
    closed_room = _room(app, "CCCCCC", "closed", "third@example.test")
    member_id = _join_as_user(app, voting_room, user_id)
    with app.state.session_factory() as db, write_transaction(db):
        closed_host = db.get(Participant, closed_room.host.participant_id)
        assert closed_host is not None
        closed_host.user_id = user_id  # the same user hosts the closed Room
    before_voting = _room_values(app, voting_room.room_id)
    _delete(app, user_id)
    assert not room_exists(app, open_room.room_id)
    assert room_exists(app, closed_room.room_id)
    with app.state.session_factory() as db:
        assert db.get(Participant, member_id) is None
        assert db.scalar(select(Participant.id).where(Participant.user_id == user_id)) is None
        closed_host = db.get(Participant, closed_room.host.participant_id)
        assert closed_host is not None and closed_host.display_name == "Deleted user"
    assert _room_values(app, voting_room.room_id)[0] == before_voting[0] + 1


def test_user_row_can_be_deleted_afterwards(app: FastAPI) -> None:
    """movie-night-rooms 5.5, D-93: no participants row is left, so the user can go."""
    room = _room(app, "AAAAAA", "closed", "host@example.test")
    user_id = _host_user_id(app, room)
    other = _room(app, "BBBBBB", "voting", "other@example.test")
    _join_as_user(app, other, user_id)
    with app.state.session_factory() as db, write_transaction(db):
        SERVICE.handle_account_deleted(db, user_id)
        db.execute(delete(UserSession).where(UserSession.user_id == user_id))
        db.execute(delete(User).where(User.id == user_id))
    with app.state.session_factory() as db:
        assert db.get(User, user_id) is None


def test_user_in_no_room_changes_nothing(app: FastAPI) -> None:
    """movie-night-rooms 5.5, taste 3.4: a user without Rooms changes nothing."""
    room = _room(app, "AAAAAA", "voting", "host@example.test")
    user_id = add_user(app, "alone@example.test")
    before = _room_values(app, room.room_id)
    before_rows = rows_of_room(app, room)
    _delete(app, user_id)
    assert _room_values(app, room.room_id) == before
    assert rows_of_room(app, room) == before_rows


def test_caller_rollback_restores_everything(app: FastAPI) -> None:
    """movie-night-rooms 5.5, D-93: the caller's rollback undoes everything."""
    open_room = _room(app, "AAAAAA", "voting", "host@example.test")
    user_id = _host_user_id(app, open_room)
    closed_room = _room(app, "BBBBBB", "closed", "other@example.test")
    member_id = _join_as_user(app, closed_room, user_id)
    before_rows = (rows_of_room(app, open_room), rows_of_room(app, closed_room))
    before_closed = _room_values(app, closed_room.room_id)
    with pytest.raises(ValueError), app.state.session_factory() as db, write_transaction(db):
        SERVICE.handle_account_deleted(db, user_id)
        raise ValueError("account deletion failed later")
    assert (rows_of_room(app, open_room), rows_of_room(app, closed_room)) == before_rows
    assert _room_values(app, closed_room.room_id) == before_closed
    with app.state.session_factory() as db:
        assert db.get(Participant, member_id) is not None


def test_without_open_transaction_raises(app: FastAPI) -> None:
    """movie-night-rooms 5.5: The service does not open a transaction itself."""
    with app.state.session_factory() as db:
        with pytest.raises(RuntimeError):
            SERVICE.handle_account_deleted(db, 1)
        assert not db.in_transaction()
