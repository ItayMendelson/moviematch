"""Room Codes: generation and Matching (`movie-night-rooms` design 3.1, D-41, D-95).

`RoomCodeGenerator` is meant to run inside `write_transaction` (`core/db`), which holds the
SQLite write lock from the first statement. No other writer can then take a code between the
check here and the caller's insert of the Room. The unique index on `rooms.code` stays the
final authority.
"""

import secrets
from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Room

# Crockford Base32 symbols: no I, L, O or U (D-41). 32 symbols, so 5 bits per character.
ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
CODE_LENGTH = 6  # BR-12: 6 x 5 bits = 30 bits (`movie-night-rooms` 7.4)
MAX_CODE_REDRAWS = 5  # [5] redraws after the first draw: at most 6 draws (D-95)

_ALPHABET_SET = frozenset(ALPHABET)


class RoomCodeUnavailableError(RuntimeError):
    """Every draw of one `generate` call collided with the code of an existing Room."""


class RoomCodeGenerator:
    def __init__(self, choice: Callable[[str], str] | None = None) -> None:
        # `secrets.choice` is looked up here, not at import, so that a test can observe it.
        self._choice = choice if choice is not None else secrets.choice

    def generate(self, session: Session) -> str:
        """Return a code that no Room in the database uses now.

        The session must be inside `write_transaction`. Draws at most 1 + `MAX_CODE_REDRAWS`
        times (BR-12, `movie-night-rooms` 1.8) and then raises `RoomCodeUnavailableError`.
        """
        if not session.in_transaction():
            raise RuntimeError("generate() must be called inside write_transaction().")
        for _ in range(1 + MAX_CODE_REDRAWS):
            code = self._draw()
            if session.scalar(select(Room.id).where(Room.code == code)) is None:
                return code
        raise RoomCodeUnavailableError(f"No free Room Code after {1 + MAX_CODE_REDRAWS} draws.")

    def _draw(self) -> str:
        return "".join(self._choice(ALPHABET) for _ in range(CODE_LENGTH))


def match_room_code(raw: str) -> str | None:
    """Matching (`movie-night-rooms` 2.12): the normalized code, or None if it is malformed.

    Leading and trailing spaces (U+0020 only) are removed and the rest is uppercased. Non-ASCII
    input is rejected first: uppercasing would turn "ſ" into "S" and "ß" into "SS", so a wrong
    code could match (D-95). Interior spaces, tabs and newlines make a code malformed.
    """
    if not raw.isascii():
        return None
    code = raw.strip(" ").upper()
    if len(code) != CODE_LENGTH or not _ALPHABET_SET.issuperset(code):
        return None
    return code
