"""Helpers for the Room expiry tests (`movie-night-rooms` task 6). Synthetic data only."""

from dataclasses import dataclass
from datetime import datetime

from fastapi import FastAPI
from sqlalchemy import func, select

from app.core.auth import create_session
from app.core.db import write_transaction
from app.models import (
    GroupRecommendation,
    InspirationMovie,
    Participant,
    RankedMovie,
    Room,
    SessionPreference,
    User,
    UserSession,
    Vote,
)
from tests.conftest import START
from tests.room_support import Member, add_guest, add_registered, add_room

# Every table whose rows belong to one Room, with the column that leads back to it.
ROOM_TABLES = {
    "rooms": (Room, Room.id),
    "participants": (Participant, Participant.room_id),
    "session_preferences": (SessionPreference, None),
    "inspiration_movies": (InspirationMovie, None),
    "group_recommendations": (GroupRecommendation, GroupRecommendation.room_id),
    "ranked_movies": (RankedMovie, RankedMovie.room_id),
    "votes": (Vote, Vote.room_id),
}


@dataclass
class FullRoom:
    room_id: int
    code: str
    host: Member
    guest: Member
    participant_ids: list[int]


def add_full_room(
    app: FastAPI, code: str, email: str, *, last_activity_at: datetime = START
) -> FullRoom:
    """A Room with a row in every table that belongs to it: a Registered Host and a Guest, both
    Session Preferences (Inspiration Movies and a Preferred Genre), a Group Recommendation with
    two Ranked Movies, and a Vote from each Participant."""
    room_id = add_room(app, code, state="voting", last_activity_at=last_activity_at)
    host = add_registered(app, room_id, email, host=True)
    guest = add_guest(app, room_id, code)
    with app.state.session_factory() as db, write_transaction(db):
        db.add(SessionPreference(participant_id=host.participant_id, submitted_at=START))
        db.add(
            SessionPreference(
                participant_id=guest.participant_id, preferred_genre_id=35, submitted_at=START
            )
        )
        db.flush()
        db.add(InspirationMovie(participant_id=host.participant_id, position=1, movie_id=9001))
        db.add(InspirationMovie(participant_id=host.participant_id, position=2, movie_id=9002))
        db.add(GroupRecommendation(room_id=room_id, generated_at=START))
        db.flush()
        db.add(RankedMovie(room_id=room_id, rank=1, movie_id=9101, score=0.8))
        db.add(RankedMovie(room_id=room_id, rank=2, movie_id=9102, score=0.6))
        db.flush()
        for member, movie_id in ((host, 9101), (guest, 9102)):
            db.add(
                Vote(
                    participant_id=member.participant_id,
                    room_id=room_id,
                    movie_id=movie_id,
                    cast_at=START,
                )
            )
    return FullRoom(room_id, code, host, guest, [host.participant_id, guest.participant_id])


def rows_of_room(app: FastAPI, room: FullRoom) -> dict[str, int]:
    """How many rows of this Room are left in each of its tables."""
    with app.state.session_factory() as db:
        counts: dict[str, int] = {}
        for name, (model, room_column) in ROOM_TABLES.items():
            query = select(func.count()).select_from(model)
            if room_column is not None:
                query = query.where(room_column == room.room_id)
            else:
                query = query.where(model.participant_id.in_(room.participant_ids))
            counts[name] = db.scalar(query) or 0
        return counts


def fresh_session_cookies(app: FastAPI, participant_id: int) -> dict[str, str]:
    """A new Session for a Registered Participant, started at the test clock's now. Tests that
    move the clock by days need it, because a Session ends after [7] days (taste 2.7)."""
    with app.state.session_factory() as db, write_transaction(db):
        participant = db.get(Participant, participant_id)
        assert participant is not None and participant.user_id is not None
        token = create_session(db, participant.user_id, app.state.clock.now(), days=7)
    return {"mm_session": token}


def room_exists(app: FastAPI, room_id: int) -> bool:
    with app.state.session_factory() as db:
        return db.get(Room, room_id) is not None


def user_and_session_counts(app: FastAPI) -> tuple[int, int]:
    with app.state.session_factory() as db:
        users = db.scalar(select(func.count()).select_from(User)) or 0
        sessions = db.scalar(select(func.count()).select_from(UserSession)) or 0
        return users, sessions
