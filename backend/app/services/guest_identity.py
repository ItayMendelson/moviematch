"""Guest tokens (`movie-night-rooms` design 2, `security-privacy.md`, D-33, D-87).

A Guest token is random and opens one Room. Only its SHA-256 hash is stored. The token itself
leaves this module once, in `IssuedGuestToken`, and reaches the browser only in the cookie
`mm_guest_<CODE>` (set by `core/auth.set_guest_cookie`). It is never put in a response body, a
log line or the database.
"""

from dataclasses import dataclass

from app.core.auth import hash_token, new_token

# A fixed 24 hours would be wrong, because Activity extends the Room. The server decides whether
# a token is valid (it is valid while its Room exists), so the cookie only has to outlive any
# realistic Room. The server does not refresh it on a repeated join (D-87).
GUEST_COOKIE_MAX_AGE_SECONDS = 30 * 24 * 60 * 60


@dataclass(frozen=True)
class IssuedGuestToken:
    token: str
    token_hash: str


class GuestIdentityService:
    def issue(self) -> IssuedGuestToken:
        token = new_token()
        return IssuedGuestToken(token=token, token_hash=hash_token(token))
