"""The privacy notice before the first Rating (taste-profile-and-recommendations Requirement 4).

Records the acknowledgement. Task 7.1 makes `RatingService` reject Ratings with 409
NOTICE_NOT_ACKNOWLEDGED while `users.notice_acknowledged_at` is null (4.2).
"""

from sqlalchemy.orm import Session, sessionmaker

from app.core.clock import Clock
from app.core.db import write_transaction
from app.models import User
from app.services.auth_service import AccountGoneError, AccountView, account_view


class PrivacyNoticeService:
    def __init__(self, session_factory: sessionmaker[Session], clock: Clock) -> None:
        self._session_factory = session_factory
        self._clock = clock

    def current_user(self, user_id: int) -> AccountView:
        with self._session_factory() as db:
            user = db.get(User, user_id)
            if user is None:
                raise AccountGoneError()
            return account_view(user)

    def acknowledge(self, user_id: int) -> AccountView:
        """Idempotent: a repeated acknowledgement keeps the first time."""
        with self._session_factory() as db, write_transaction(db):
            user = db.get(User, user_id)
            if user is None:
                raise AccountGoneError()
            if user.notice_acknowledged_at is None:
                user.notice_acknowledged_at = self._clock.now()
            return account_view(user)
