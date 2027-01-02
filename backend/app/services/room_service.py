"""Create and join a Room (`movie-night-rooms` Requirements 1 and 2, design 3.3, D-87).

Each operation runs in one `write_transaction`: the Room lookup, the existing-participation
check, the state, capacity and name checks, and the insert. The write lock is held from the first
statement, so concurrent joins cannot exceed [8] Participants (2.6) or take the same name (2.13).
Nothing here calls the Movie Data Provider (6.2).

Error messages are fixed texts. They never contain a display name, Room Code or token.
"""

import unicodedata
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.auth import Actor, Anonymous, Guest, RegisteredUser
from app.core.clock import Clock
from app.core.db import write_transaction
from app.core.errors import AppError
from app.core.rate_limit import SlidingWindowLimiter
from app.models import Participant, Room, User
from app.models.room import MAX_DISPLAY_NAME_LENGTH
from app.services.activity_tracker import ActivityTracker
from app.services.auth_service import AccountGoneError
from app.services.guest_identity import GuestIdentityService
from app.services.room_codes import RoomCodeGenerator
from app.services.room_guard import RoomGuard

MAX_PARTICIPANTS = 8  # [8] Participants (BR-13, 2.6)
# "More than [10] failed attempts within 1 minute" (2.9): 11 failures are processed and the 12th
# attempt is answered with 429. The limiter blocks a key that already holds this many failures.
JOIN_MAX_FAILURES = 10 + 1
JOIN_WINDOW_SECONDS = 60
GUEST_NOTICE = (
    "Guest participation is temporary. Your name and choices are deleted with this Room."  # 2.3
)
_INVALID_CATEGORIES = frozenset({"Cc", "Cs"})  # control characters and surrogates


def join_limiter() -> SlidingWindowLimiter:
    return SlidingWindowLimiter(JOIN_MAX_FAILURES, JOIN_WINDOW_SECONDS)


@dataclass(frozen=True)
class CreatedRoom:
    code: str
    participant_id: int


@dataclass(frozen=True)
class JoinResult:
    code: str
    participant_id: int
    display_name: str
    is_host: bool
    is_guest: bool
    created: bool  # False for the existing participation of a repeated join (2.4, 2.11)
    guest_token: str | None  # only for a new Guest; the router puts it in the cookie


def clean_guest_name(raw: object) -> str | None:
    """A Guest name as it is stored, or None when it is not valid (2.8).

    Trimmed as in D-65, then 1 to 40 characters. Control characters (Unicode category Cc) and
    surrogates (Cs) are refused: a lone surrogate cannot be encoded for the database, and a NUL
    breaks the length check, so both would be a 500. The name keeps the form the Guest typed.
    """
    if not isinstance(raw, str):
        return None
    name = raw.strip()
    if not 1 <= len(name) <= MAX_DISPLAY_NAME_LENGTH:
        return None
    if any(unicodedata.category(char) in _INVALID_CATEGORIES for char in name):
        return None
    return name


def name_key(name: str) -> str:
    """Comparison key for 2.13: the same visible name in composed or decomposed form, in any
    case, gives the same key. Unicode NFC, then casefold, then NFC again, because a casefolded
    character can itself be decomposed."""
    composed = unicodedata.normalize("NFC", name)
    return unicodedata.normalize("NFC", composed.casefold())


def _invalid_name() -> AppError:
    return AppError(400, "INVALID_INPUT", "A display name of 1 to 40 characters is required.")


class RoomService:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        guard: RoomGuard,
        tracker: ActivityTracker,
        codes: RoomCodeGenerator,
        guests: GuestIdentityService,
        clock: Clock,
    ) -> None:
        self._session_factory = session_factory
        self._guard = guard
        self._tracker = tracker
        self._codes = codes
        self._guests = guests
        self._clock = clock

    def create_room(self, user_id: int) -> CreatedRoom:
        """Create a `collecting` Room and its Host Participant in one transaction (1.1, 1.3).

        If the code generator runs out of draws, `RoomCodeUnavailableError` is not caught: the
        transaction rolls back, nothing is written and the client gets 500 (D-87).
        """
        now = self._clock.now()
        with self._session_factory() as db, write_transaction(db):
            user = db.get(User, user_id)
            if user is None:  # deleted after the Actor was resolved
                raise AccountGoneError()
            code = self._codes.generate(db)
            room = Room(code=code, state="collecting", created_at=now, last_activity_at=now)
            db.add(room)
            db.flush()
            host = Participant(
                room_id=room.id,
                user_id=user.id,
                display_name=user.display_name,
                guest_token_hash=None,
                is_host=True,  # BR-20: the creator is the one Host
                joined_at=now,
            )
            db.add(host)
            db.flush()
            return CreatedRoom(code=code, participant_id=host.id)

    def join(self, raw_code: str, actor: Actor, raw_name: object) -> JoinResult:
        """Join a Room, or return the existing participation (2.1, 2.2, 2.4, 2.11).

        A Registered User's account name is used and any given name is ignored. Any other
        visitor needs a valid name, except a Guest whose token already opens this Room.
        """
        name = None if isinstance(actor, RegisteredUser) else clean_guest_name(raw_name)
        if isinstance(actor, Anonymous) and name is None:
            raise _invalid_name()  # request shape, before the Room lookup (D-35 step 1)
        with self._session_factory() as db, write_transaction(db):
            user = self._load_user(db, actor)
            room = self._find_room(
                db, raw_code, needs_name=isinstance(actor, Guest) and name is None
            )
            existing = self._guard.find_participant(db, room, actor)
            if existing is not None:  # any Room state, before 2.6 and 2.7
                return self._result(room, existing, created=False, guest_token=None)
            if name is None and user is None:
                raise _invalid_name()  # a Guest of another Room, without a valid name
            if room.state == "closed":
                raise AppError(409, "ROOM_CLOSED", "Voting has ended for this room.")
            if room.state != "collecting":  # 2.7
                raise AppError(
                    409,
                    "ROOM_NOT_ACCEPTING_PARTICIPANTS",
                    "This Room no longer accepts new Participants.",
                )
            self._check_capacity(db, room)  # BR-13, 2.6
            if user is not None:
                display_name, issued = user.display_name, None
            elif name is not None:
                self._check_name_free(db, room, name)  # 2.13
                display_name, issued = name, self._guests.issue()
            else:
                raise _invalid_name()
            participant = Participant(
                room_id=room.id,
                user_id=user.id if user is not None else None,
                display_name=display_name,
                guest_token_hash=issued.token_hash if issued is not None else None,
                is_host=False,
                joined_at=self._clock.now(),
            )
            db.add(participant)
            db.flush()
            self._tracker.record(db, room.id)  # a new join is Activity (5.2)
            token = issued.token if issued is not None else None
            return self._result(room, participant, created=True, guest_token=token)

    @staticmethod
    def _load_user(db: Session, actor: Actor) -> User | None:
        if not isinstance(actor, RegisteredUser):
            return None
        user = db.get(User, actor.user_id)
        if user is None:  # deleted after the Actor was resolved
            raise AccountGoneError()
        return user

    def _find_room(self, db: Session, raw_code: str, *, needs_name: bool) -> Room:
        try:
            return self._guard.find_live_room(db, raw_code)
        except AppError as exc:
            if needs_name and exc.code == "ROOM_NOT_FOUND":
                # A Guest without a valid name gets 400 for any code, so the answer does not
                # tell whether the code exists (D-87).
                raise _invalid_name() from None
            raise

    @staticmethod
    def _check_capacity(db: Session, room: Room) -> None:
        count = db.scalar(
            select(func.count()).select_from(Participant).where(Participant.room_id == room.id)
        )
        if count is not None and count >= MAX_PARTICIPANTS:
            raise AppError(409, "ROOM_FULL", "This Room is full.")

    @staticmethod
    def _check_name_free(db: Session, room: Room, name: str) -> None:
        taken = db.scalars(select(Participant.display_name).where(Participant.room_id == room.id))
        key = name_key(name)
        if any(name_key(other) == key for other in taken):
            raise AppError(409, "NAME_TAKEN", "That name is already used in this Room.")

    @staticmethod
    def _result(
        room: Room, participant: Participant, *, created: bool, guest_token: str | None
    ) -> JoinResult:
        return JoinResult(
            code=room.code,
            participant_id=participant.id,
            display_name=participant.display_name,
            is_host=participant.is_host,
            is_guest=participant.guest_token_hash is not None,
            created=created,
            guest_token=guest_token,
        )
