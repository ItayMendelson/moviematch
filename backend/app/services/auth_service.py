"""Register, sign in and sign out (taste-profile-and-recommendations Requirements 1 and 2, BR-1).

Passwords are hashed and verified outside every write transaction, so the write lock is never
held during argon2. The sign-in limiter counts an attempt before the password is checked
(`try_begin`) and cancels that count unless the credentials were wrong, so only wrong
credentials count as failures (2.5, D-64, D-65).
"""

import unicodedata
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.core.auth import create_session, delete_session
from app.core.clock import Clock
from app.core.db import write_transaction
from app.core.errors import AppError
from app.core.rate_limit import SlidingWindowLimiter
from app.models import User
from app.services.passwords import PasswordHashing

SIGN_IN_MAX_FAILURES = 5  # [5] failed attempts (2.5)
SIGN_IN_WINDOW_SECONDS = 10 * 60  # within 10 minutes (2.5)


class EmailTakenError(AppError):
    def __init__(self) -> None:
        super().__init__(409, "EMAIL_TAKEN", "An account with this email already exists.")


class InvalidCredentialsError(AppError):
    """One message for an unknown email, a wrong password and a deleted account (2.3, 3.2)."""

    def __init__(self) -> None:
        super().__init__(401, "INVALID_CREDENTIALS", "Email or password is incorrect.")


class TooManyAttemptsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            429, "TOO_MANY_ATTEMPTS", "Too many sign-in attempts. Please try again later."
        )


class AccountGoneError(AppError):
    """The Session's user no longer exists, for example deleted in a parallel request."""

    def __init__(self) -> None:
        super().__init__(401, "NOT_SIGNED_IN", "Please sign in.")


@dataclass(frozen=True)
class AccountView:
    id: int
    display_name: str
    notice_acknowledged: bool


def normalize_email(raw: str) -> str:
    """The one normalization for storage, lookup and the limiter key (D-65).

    Surrounding spaces are removed, Unicode is composed (NFC) and all letters are lowercased,
    so the same address always gives the same account and the same counter.
    """
    return unicodedata.normalize("NFC", raw.strip()).lower()


def account_view(user: User) -> AccountView:
    return AccountView(
        id=user.id,
        display_name=user.display_name,
        notice_acknowledged=user.notice_acknowledged_at is not None,
    )


def sign_in_limiter() -> SlidingWindowLimiter:
    return SlidingWindowLimiter(SIGN_IN_MAX_FAILURES, SIGN_IN_WINDOW_SECONDS)


class AuthService:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        passwords: PasswordHashing,
        limiter: SlidingWindowLimiter,
        clock: Clock,
        session_days: int,
    ) -> None:
        self._session_factory = session_factory
        self._passwords = passwords
        self._limiter = limiter
        self._clock = clock
        self._session_days = session_days

    def register(self, display_name: str, email: str, password: str) -> tuple[AccountView, str]:
        """Create a Registered User and a Session (1.1). Returns the view and the token."""
        email = normalize_email(email)
        password_hash = self._passwords.hash(password)  # before the write lock
        now = self._clock.now()
        try:
            with self._session_factory() as db, write_transaction(db):
                # BEGIN IMMEDIATE serializes registrations, so this check cannot race (1.5).
                if db.scalar(select(User.id).where(User.email == email)) is not None:
                    raise EmailTakenError()
                user = User(
                    email=email,
                    display_name=display_name,
                    password_hash=password_hash,
                    created_at=now,
                )
                db.add(user)
                db.flush()
                token = create_session(db, user.id, now, self._session_days)
                view = account_view(user)
        except IntegrityError as exc:
            if "users.email" in str(exc.orig):
                raise EmailTakenError() from None
            raise
        return view, token

    def sign_in(self, email: str, password: str) -> tuple[AccountView, str]:
        """Start a Session for correct credentials (2.1); otherwise 401 or 429 (2.3, 2.5)."""
        key = normalize_email(email)
        ticket = self._limiter.try_begin(key)
        if ticket is None:
            raise TooManyAttemptsError()  # nothing recorded, so the block is not extended
        try:
            result = self._check_and_start_session(key, password)
        except InvalidCredentialsError:
            raise  # the attempt stays counted as a failure
        except BaseException:
            self._limiter.cancel(ticket)  # an unexpected error is not a failed sign-in
            raise
        self._limiter.cancel(ticket)  # success removes only its own entry, not earlier ones
        return result

    def sign_out(self, token: str) -> None:
        """End the Session, so the cookie no longer grants access (2.2)."""
        with self._session_factory() as db, write_transaction(db):
            delete_session(db, token)

    def _check_and_start_session(self, email: str, password: str) -> tuple[AccountView, str]:
        with self._session_factory() as db:
            row = db.execute(select(User.id, User.password_hash).where(User.email == email)).first()
        if row is None:
            self._passwords.verify_dummy(password)  # same cost as a real check (2.3)
            raise InvalidCredentialsError()
        if not self._passwords.verify(row.password_hash, password):
            raise InvalidCredentialsError()
        with self._session_factory() as db, write_transaction(db):
            user = db.get(User, row.id)
            if user is None:  # deleted after the password check
                raise InvalidCredentialsError()
            token = create_session(db, user.id, self._clock.now(), self._session_days)
            return account_view(user), token
