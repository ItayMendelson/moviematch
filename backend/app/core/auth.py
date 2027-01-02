"""Sessions and Actor resolution (`security-privacy.md`, D-33).

The Actor is resolved in this order: a valid `mm_session` gives a Registered User, otherwise a
valid Guest token gives a Guest, otherwise the Actor is anonymous.

`get_actor` never raises. Each endpoint calls `require_registered_user` as its first statement,
after FastAPI has validated the request, so that a malformed request gets 400 before 401 or 403
(error precedence steps 1 to 3, D-35). `get_actor` reads with its own short session and closes
it, so the request's session has no transaction open when `write_transaction` starts.
"""

import hashlib
import secrets
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal

from fastapi import Request, Response
from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.clock import Clock
from app.core.errors import AppError
from app.models import Participant, UserSession

SESSION_COOKIE = "mm_session"
GUEST_COOKIE_PREFIX = "mm_guest_"
TOKEN_BYTES = 32  # 256 bits

GuestCode = Literal["GUEST_NOT_ALLOWED", "GUEST_CANNOT_RATE", "GUEST_CANNOT_CREATE_ROOM"]
_GUEST_MESSAGES: dict[GuestCode, str] = {
    "GUEST_NOT_ALLOWED": "Guests cannot use account features.",
    "GUEST_CANNOT_RATE": "Guests cannot rate Movies.",
    "GUEST_CANNOT_CREATE_ROOM": "Guests cannot create a Room.",
}


@dataclass(frozen=True)
class RegisteredUser:
    user_id: int
    session_id: int


@dataclass(frozen=True)
class Guest:
    participations: frozenset[tuple[int, int]]  # (Room ID, Participant ID) pairs


@dataclass(frozen=True)
class Anonymous:
    pass


Actor = RegisteredUser | Guest | Anonymous

# Finds the (Room ID, Participant ID) pairs that Guest token values open. The real lookup is
# `lookup_guest_participations`; tests may pass their own.
GuestLookup = Callable[[Session, Sequence[str]], frozenset[tuple[int, int]]]


def lookup_guest_participations(db: Session, tokens: Sequence[str]) -> frozenset[tuple[int, int]]:
    """Read-only. Find the Participants whose stored token hash matches one of the tokens.

    Only hashes are compared, and nothing is logged. The lookup ignores Room expiry: the Room
    has to answer 404 for an expired Room that is not deleted yet (`movie-night-rooms` 5.4,
    D-86), and `RoomGuard` owns that check. Once the Room is deleted, its Participants are
    gone, so the token opens nothing and the Actor is anonymous. The pairs are a hint from an
    earlier session: `RoomGuard.check` loads the Participant again.
    """
    hashes = {hash_token(token) for token in tokens}
    rows = db.execute(
        select(Participant.room_id, Participant.id).where(Participant.guest_token_hash.in_(hashes))
    ).all()
    return frozenset((row.room_id, row.id) for row in rows)


def new_token() -> str:
    return secrets.token_urlsafe(TOKEN_BYTES)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(db: Session, user_id: int, now: datetime, days: int) -> str:
    """Store a new Session and return its token, which is never stored in plain form.

    Must run inside `write_transaction`. The user's expired Sessions are deleted in the same
    write, so that expired rows do not pile up (D-64).
    """
    if not db.in_transaction():
        raise RuntimeError("create_session() must run inside write_transaction().")
    db.execute(
        delete(UserSession).where(UserSession.user_id == user_id, UserSession.expires_at < now)
    )
    token = new_token()
    db.add(
        UserSession(
            user_id=user_id,
            token_hash=hash_token(token),
            created_at=now,
            expires_at=now + timedelta(days=days),
        )
    )
    db.flush()
    return token


def delete_session(db: Session, token: str) -> None:
    """End one Session, for sign-out. Must run inside `write_transaction`."""
    if not db.in_transaction():
        raise RuntimeError("delete_session() must run inside write_transaction().")
    db.execute(delete(UserSession).where(UserSession.token_hash == hash_token(token)))


def resolve_actor(
    db: Session, cookies: Mapping[str, str], now: datetime, guest_lookup: GuestLookup
) -> Actor:
    """Read-only. A Session is valid until `expires_at` inclusive: it ends when it started
    more than [7] days ago (taste-profile-and-recommendations 2.6, 2.7)."""
    token = cookies.get(SESSION_COOKIE)
    if token:
        row = db.execute(
            select(UserSession.id, UserSession.user_id).where(
                UserSession.token_hash == hash_token(token),
                UserSession.expires_at >= now,
            )
        ).first()
        if row is not None:
            return RegisteredUser(user_id=row.user_id, session_id=row.id)
    guest_tokens = [
        value for name, value in cookies.items() if name.startswith(GUEST_COOKIE_PREFIX) and value
    ]
    if guest_tokens:
        participations = guest_lookup(db, guest_tokens)
        if participations:
            return Guest(participations=participations)
    return Anonymous()


def get_actor(request: Request) -> Actor:
    """FastAPI dependency. Uses its own session and closes it before the endpoint runs."""
    factory: sessionmaker[Session] = request.app.state.session_factory
    clock: Clock = request.app.state.clock
    guest_lookup: GuestLookup = request.app.state.guest_lookup
    with factory() as db:
        return resolve_actor(db, request.cookies, clock.now(), guest_lookup)


def require_registered_user(
    actor: Actor, guest_code: GuestCode = "GUEST_NOT_ALLOWED"
) -> RegisteredUser:
    """401 NOT_SIGNED_IN for anonymous requests (2.4), 403 for Guests (6.6, 9.3)."""
    if isinstance(actor, RegisteredUser):
        return actor
    if isinstance(actor, Guest):
        raise AppError(403, guest_code, _GUEST_MESSAGES[guest_code])
    raise AppError(401, "NOT_SIGNED_IN", "Please sign in.")


def require_signed_in(actor: Actor) -> RegisteredUser | Guest:
    """Any Registered User or Guest. Anonymous requests get 401 NOT_SIGNED_IN (D-35 step 2)."""
    if isinstance(actor, Anonymous):
        raise AppError(401, "NOT_SIGNED_IN", "Please sign in.")
    return actor


def set_session_cookie(response: Response, token: str, *, days: int, secure: bool) -> None:
    """The only place that sets `mm_session` (taste-profile-and-recommendations 11.2)."""
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=days * 24 * 60 * 60,
        path="/",
        httponly=True,
        samesite="lax",
        secure=secure,
    )


def set_guest_cookie(
    response: Response, room_code: str, token: str, *, max_age_seconds: int, secure: bool
) -> None:
    """The only place that sets `mm_guest_<CODE>` (`security-privacy.md`, D-33, D-87).
    `room_code` is the normalized code. `Path=/api`, so that account endpoints see the Guest."""
    response.set_cookie(
        f"{GUEST_COOKIE_PREFIX}{room_code}",
        token,
        max_age=max_age_seconds,
        path="/api",
        httponly=True,
        samesite="lax",
        secure=secure,
    )


def clear_session_cookie(response: Response, *, secure: bool) -> None:
    response.delete_cookie(SESSION_COOKIE, path="/", httponly=True, samesite="lax", secure=secure)
