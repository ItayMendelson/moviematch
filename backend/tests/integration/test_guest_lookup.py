"""Guest token lookup in `core/auth` (`movie-night-rooms` task 2, D-86)."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.auth import hash_token, lookup_guest_participations
from app.models import Participant
from tests.room_support import ActorDep, add_guest, add_outsider, add_registered, add_room


def _lookup(app: FastAPI, tokens: list[str]) -> frozenset[tuple[int, int]]:
    with app.state.session_factory() as db:
        return lookup_guest_participations(db, tokens)


def test_a_token_opens_its_own_participant_only(app: FastAPI) -> None:
    room_a, room_b = add_room(app, "AAAAAA"), add_room(app, "BBBBBB")
    guest_a = add_guest(app, room_a, "AAAAAA")
    guest_b = add_guest(app, room_b, "BBBBBB", "Other")
    token_a = guest_a.cookies["mm_guest_AAAAAA"]
    token_b = guest_b.cookies["mm_guest_BBBBBB"]
    assert _lookup(app, [token_a]) == {(room_a, guest_a.participant_id)}
    assert _lookup(app, [token_a, token_b]) == {
        (room_a, guest_a.participant_id),
        (room_b, guest_b.participant_id),
    }


def test_unknown_tokens_and_the_empty_list_open_nothing(app: FastAPI) -> None:
    room = add_room(app, "AAAAAA")
    add_guest(app, room, "AAAAAA")
    assert _lookup(app, ["not-a-token"]) == frozenset()
    assert _lookup(app, []) == frozenset()


def test_only_the_hash_is_stored_and_the_hash_is_not_a_token(app: FastAPI) -> None:
    room = add_room(app, "AAAAAA")
    token = add_guest(app, room, "AAAAAA").cookies["mm_guest_AAAAAA"]
    with app.state.session_factory() as db:
        stored = db.scalars(select(Participant.guest_token_hash)).all()
    assert stored == [hash_token(token)]
    assert token not in stored
    assert _lookup(app, [hash_token(token)]) == frozenset()  # the hash is not a credential


def test_the_default_lookup_gives_a_guest_actor_and_a_registered_user_wins(app: FastAPI) -> None:
    @app.get("/api/test/actor")
    def which(actor: ActorDep) -> dict[str, str]:
        return {"actor": type(actor).__name__}

    room = add_room(app, "AAAAAA")
    guest = add_guest(app, room, "AAAAAA")
    member = add_registered(app, room, "member@example.test")
    assert TestClient(app, cookies=guest.cookies).get("/api/test/actor").json() == {
        "actor": "Guest"
    }
    both = {**guest.cookies, **member.cookies}
    assert TestClient(app, cookies=both).get("/api/test/actor").json() == {
        "actor": "RegisteredUser"
    }
    assert TestClient(app, cookies=add_outsider(app, "o@example.test")).get(
        "/api/test/actor"
    ).json() == {"actor": "RegisteredUser"}
