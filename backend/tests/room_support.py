"""Test helpers for Room tests: real rows, real cookies, test-only routes. Synthetic data only.

The routes exist only in tests. They call `RoomGuard` and `ActivityTracker` the way the Room
endpoints will: a read on the request session, a change inside `write_transaction`.
"""

import json
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.auth import (
    Actor,
    create_session,
    get_actor,
    hash_token,
    new_token,
    require_registered_user,
)
from app.core.db import get_db, write_transaction
from app.core.errors import AppError
from app.models import Participant, Room, User
from app.services.activity_tracker import ActivityTracker
from app.services.room_guard import RoomGuard, StateRejection
from tests.conftest import START

ActorDep = Annotated[Actor, Depends(get_actor)]
DbDep = Annotated[Session, Depends(get_db)]

NOT_COLLECTING = StateRejection("ROOM_NOT_COLLECTING", "Session Preferences are closed.")
FAKE_HASH = "not-a-real-argon2-hash"
GUEST_NAME = "Guest-Zed-Quux"
ROOM_CODES = ("AAAAAA", "BBBBBB")


@dataclass
class Member:
    participant_id: int
    cookies: dict[str, str]


def add_user(app: FastAPI, email: str, display_name: str = "Ada") -> int:
    with app.state.session_factory() as db, write_transaction(db):
        user = User(
            email=email, display_name=display_name, password_hash=FAKE_HASH, created_at=START
        )
        db.add(user)
        db.flush()
        return user.id


def add_room(
    app: FastAPI, code: str, *, state: str = "collecting", last_activity_at: datetime = START
) -> int:
    with app.state.session_factory() as db, write_transaction(db):
        room = Room(code=code, state=state, created_at=START, last_activity_at=last_activity_at)
        db.add(room)
        db.flush()
        return room.id


def add_registered(app: FastAPI, room_id: int, email: str, *, host: bool = False) -> Member:
    user_id = add_user(app, email)
    with app.state.session_factory() as db, write_transaction(db):
        participant = Participant(
            room_id=room_id, user_id=user_id, display_name="Ada", is_host=host, joined_at=START
        )
        db.add(participant)
        db.flush()
        participant_id = participant.id
        token = create_session(db, user_id, START, days=7)
    return Member(participant_id, {"mm_session": token})


def add_outsider(app: FastAPI, email: str, display_name: str = "Ada") -> dict[str, str]:
    """A signed-in Registered User who is in no Room."""
    user_id = add_user(app, email, display_name)
    with app.state.session_factory() as db, write_transaction(db):
        return {"mm_session": create_session(db, user_id, START, days=7)}


def add_guest(app: FastAPI, room_id: int, code: str, name: str = GUEST_NAME) -> Member:
    token = new_token()
    with app.state.session_factory() as db, write_transaction(db):
        participant = Participant(
            room_id=room_id,
            user_id=None,
            display_name=name,
            guest_token_hash=hash_token(token),
            is_host=False,
            joined_at=START,
        )
        db.add(participant)
        db.flush()
        return Member(participant.id, {f"mm_guest_{code}": token})


def room_row(app: FastAPI, room_id: int) -> tuple[int, datetime, str]:
    with app.state.session_factory() as db:
        room = db.get(Room, room_id)
        assert room is not None
        return room.version, room.last_activity_at, room.state


def set_state(app: FastAPI, room_id: int, state: str) -> None:
    with app.state.session_factory() as db, write_transaction(db):
        room = db.get(Room, room_id)
        assert room is not None
        room.state = state


def install_routes(
    app: FastAPI,
    database_path: Path,
    between_checks: Callable[[], None] = lambda: None,
) -> None:
    guard = RoomGuard(app.state.clock)
    tracker = ActivityTracker(app.state.clock)

    @app.get("/api/test/rooms/{code}")
    def read(code: str, actor: ActorDep, db: DbDep) -> dict[str, object]:
        access = guard.check(db, code, actor)
        return {"room_id": access.room.id, "participant_id": access.participant.id}

    @app.post("/api/test/rooms/{code}/change")
    def change(
        code: str,
        actor: ActorDep,
        db: DbDep,
        host_only: bool = False,
        participant_id: int | None = None,
        collecting_only: bool = False,
        fail_after: bool = False,
    ) -> dict[str, object]:
        rejected = (
            {"voting": NOT_COLLECTING, "awaiting_host_choice": NOT_COLLECTING}
            if collecting_only
            else None
        )
        with write_transaction(db):
            access = guard.check(
                db,
                code,
                actor,
                change=True,
                host_only=host_only,
                participant_id=participant_id,
                rejected_states=rejected,
            )
            room = tracker.record(db, access.room.id)
            if fail_after:
                raise AppError(400, "INVALID_INPUT", "Rolled back.")
            # Read from access.room, which endpoints will use to return `version`.
            return {
                "version": access.room.version,
                "last_activity_at": access.room.last_activity_at.isoformat(),
                "same_object": access.room is room,
            }

    @app.get("/api/test/rooms/{code}/find")
    def find(code: str, db: DbDep) -> dict[str, object]:
        room = guard.find_live_room(db, code)
        return {"room_id": room.id, "state": room.state}

    @app.post("/api/test/rooms/{code}/two-stage")
    def two_stage(code: str, actor: ActorDep, db: DbDep) -> dict[str, object]:
        """The Session Preference pattern: check early on a short session, then again inside
        the write transaction (`RoomGuard` module docstring)."""
        with app.state.session_factory() as early:
            guard.check(early, code, actor, change=True)
        between_checks()  # a provider call would be here
        with write_transaction(db):
            access = guard.check(db, code, actor, change=True)
            tracker.record(db, access.room.id)
        return {"ok": True}

    @app.post("/api/test/rooms/{code}/lock-probe")
    def lock_probe(code: str, actor: ActorDep, db: DbDep) -> dict[str, bool]:
        with write_transaction(db):
            guard.check(db, code, actor, change=True)
            other = sqlite3.connect(database_path, timeout=0.05, isolation_level=None)
            try:
                other.execute("BEGIN IMMEDIATE")
                other.execute("ROLLBACK")
                locked = False
            except sqlite3.OperationalError:
                locked = True
            finally:
                other.close()
        return {"locked": locked}

    @app.get("/api/test/account")
    def account(actor: ActorDep) -> dict[str, int]:
        return {"user_id": require_registered_user(actor).user_id}


# --- Creating and joining through the real endpoints (`movie-night-rooms` task 3) ---

CLIENT_ADDRESS = "203.0.113.7"  # documentation address (RFC 5737)


def client_for(
    app: FastAPI, cookies: dict[str, str] | None = None, *, address: str = CLIENT_ADDRESS
) -> TestClient:
    return TestClient(app, cookies=cookies or {}, client=(address, 50000))


def create_room(client: TestClient) -> Response:
    return client.post("/api/rooms")


def join(client: TestClient, code: str, body: dict[str, object] | None = None) -> Response:
    """POST the join. The body is sent with ASCII escapes (`json.dumps`), because httpx's own
    encoder cannot send a lone surrogate such as "\\ud800", which a client could send."""
    url = f"/api/rooms/{code}/participants"
    if body is None:
        return client.post(url)
    content = json.dumps(body).encode()
    return client.post(url, content=content, headers={"Content-Type": "application/json"})


def join_as(client: TestClient, code: str, name: object) -> Response:
    return join(client, code, {"display_name": name})


def error(response: Response) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]


def guest_cookie_value(response: Response, code: str) -> str | None:
    return response.cookies.get(f"mm_guest_{code}")


def participant_rows(app: FastAPI, room_id: int) -> list[Participant]:
    with app.state.session_factory() as db:
        return list(db.scalars(select(Participant).where(Participant.room_id == room_id)))


def room_id_of(app: FastAPI, code: str) -> int:
    with app.state.session_factory() as db:
        room_id = db.scalar(select(Room.id).where(Room.code == code))
        assert room_id is not None
        return room_id


def room_count(app: FastAPI) -> int:
    with app.state.session_factory() as db:
        return db.scalar(select(func.count()).select_from(Room)) or 0


def fill_room(app: FastAPI, room_id: int, code: str, total: int) -> None:
    """Add Guests until the Room has `total` Participants."""
    have = len(participant_rows(app, room_id))
    for index in range(total - have):
        add_guest(app, room_id, code, f"Filler {index}")
