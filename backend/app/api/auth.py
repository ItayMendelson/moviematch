"""Register, sign in and sign out (taste-profile-and-recommendations design 3.1).

Routers validate input and delegate. Request models reject unknown fields (1.7). A malformed
body gets 400 INVALID_INPUT before the sign-in rate limit is checked, because the limit is
keyed by the email inside the body (D-65).
"""

from typing import Annotated

from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, Depends, Request, Response
from pydantic import AfterValidator, BaseModel, ConfigDict, StringConstraints

from app.core.auth import (
    SESSION_COOKIE,
    Actor,
    clear_session_cookie,
    get_actor,
    require_registered_user,
    set_session_cookie,
)
from app.core.config import Settings
from app.services.auth_service import AccountView, AuthService
from app.services.display_names import has_forbidden_characters

MAX_EMAIL_LENGTH = 320
MIN_PASSWORD_LENGTH = 8  # [8] characters (1.9)
MAX_PASSWORD_LENGTH = 128  # D-65

router = APIRouter(prefix="/api/auth")


def _check_email_syntax(value: str) -> str:
    """Syntax only, no DNS lookup (1.8). The error never repeats the value."""
    try:
        validate_email(value.strip(), check_deliverability=False)
    except EmailNotValidError:
        raise ValueError("not a valid email address") from None
    return value


def _check_display_name_characters(value: str) -> str:
    """The same character rule as Guest names (D-65). The error never repeats the value."""
    if has_forbidden_characters(value):
        raise ValueError("contains a control character")
    return value


DisplayName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=40),
    AfterValidator(_check_display_name_characters),
]
RegisterEmail = Annotated[
    str, StringConstraints(max_length=MAX_EMAIL_LENGTH), AfterValidator(_check_email_syntax)
]
NewPassword = Annotated[
    str, StringConstraints(min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)
]


class RegisterIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: DisplayName
    email: RegisterEmail
    password: NewPassword


class SignInIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: Annotated[str, StringConstraints(max_length=MAX_EMAIL_LENGTH)]
    password: Annotated[str, StringConstraints(max_length=MAX_PASSWORD_LENGTH)]


class AccountOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    display_name: str
    notice_acknowledged: bool


def account_out(view: AccountView) -> AccountOut:
    return AccountOut(
        id=view.id, display_name=view.display_name, notice_acknowledged=view.notice_acknowledged
    )


def get_auth_service(request: Request) -> AuthService:
    service: AuthService = request.app.state.auth_service
    return service


def get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


ActorDep = Annotated[Actor, Depends(get_actor)]
AuthDep = Annotated[AuthService, Depends(get_auth_service)]
SettingsDep = Annotated[Settings, Depends(get_settings)]


@router.post("/register", status_code=201)
def register(
    body: RegisterIn, response: Response, service: AuthDep, settings: SettingsDep
) -> AccountOut:
    view, token = service.register(body.display_name, body.email, body.password)
    set_session_cookie(response, token, days=settings.session_days, secure=settings.cookie_secure)
    return account_out(view)


@router.post("/sign-in")
def sign_in(
    body: SignInIn, response: Response, service: AuthDep, settings: SettingsDep
) -> AccountOut:
    view, token = service.sign_in(body.email, body.password)
    set_session_cookie(response, token, days=settings.session_days, secure=settings.cookie_secure)
    return account_out(view)


@router.post("/sign-out", status_code=204)
def sign_out(
    request: Request, actor: ActorDep, service: AuthDep, settings: SettingsDep
) -> Response:
    require_registered_user(actor)  # 401 NOT_SIGNED_IN, Guests 403 GUEST_NOT_ALLOWED
    service.sign_out(request.cookies[SESSION_COOKIE])
    response = Response(status_code=204)
    clear_session_cookie(response, secure=settings.cookie_secure)
    return response
