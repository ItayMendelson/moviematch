"""The signed-in user's own data and the privacy notice (design 3.1; Requirement 4).

For now `GET /api/me` returns only the ID, the display name and the notice status. The
initialization status and counts come with the Ratings (tasks 7.2 and 8.1).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.api.auth import AccountOut, ActorDep, account_out
from app.core.auth import require_registered_user
from app.services.privacy_notice_service import PrivacyNoticeService

router = APIRouter(prefix="/api/me")


def get_privacy_notice_service(request: Request) -> PrivacyNoticeService:
    service: PrivacyNoticeService = request.app.state.privacy_notice_service
    return service


NoticeDep = Annotated[PrivacyNoticeService, Depends(get_privacy_notice_service)]


@router.get("")
def get_me(actor: ActorDep, service: NoticeDep) -> AccountOut:
    user = require_registered_user(actor)  # 401 (2.4), Guests 403 GUEST_NOT_ALLOWED (9.3)
    return account_out(service.current_user(user.user_id))


@router.post("/privacy-notice")
def acknowledge_privacy_notice(actor: ActorDep, service: NoticeDep) -> AccountOut:
    user = require_registered_user(actor)
    return account_out(service.acknowledge(user.user_id))
