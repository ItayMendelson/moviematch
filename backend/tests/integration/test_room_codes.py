"""Room Code generation and Matching (`movie-night-rooms` task 1.2) against a real database."""

import math
import secrets
from collections.abc import Callable, Iterator
from datetime import UTC, datetime

import pytest
from sqlalchemy import Engine, func, insert, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.db import write_transaction
from app.models import Room
from app.services.room_codes import (
    ALPHABET,
    CODE_LENGTH,
    MAX_CODE_REDRAWS,
    RoomCodeGenerator,
    RoomCodeUnavailableError,
    match_room_code,
)

NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)


def _scripted(codes: list[str]) -> Callable[[str], str]:
    """A `choice` that returns the characters of the given codes, one character per call."""
    characters: Iterator[str] = iter("".join(codes))

    def choice(alphabet: str) -> str:
        assert alphabet == ALPHABET
        return next(characters)

    return choice


def _add_room(db: Session, code: str) -> None:
    db.execute(
        insert(Room).values(code=code, state="collecting", created_at=NOW, last_activity_at=NOW)
    )


def _room_count(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Room)) or 0


# --- the alphabet and the format -----------------------------------------------------------


def test_the_alphabet_is_crockford_base32_without_i_l_o_u() -> None:
    assert len(ALPHABET) == 32
    assert len(set(ALPHABET)) == 32
    assert "".join(sorted(ALPHABET)) == ALPHABET
    assert set(ALPHABET) == set("0123456789ABCDEFGHJKMNPQRSTVWXYZ")
    assert not set("ILOU") & set(ALPHABET)


def test_req_7_4_a_code_carries_at_least_30_bits() -> None:
    """movie-night-rooms 7.4: [6] characters from an alphabet of at least 32 symbols."""
    assert CODE_LENGTH >= 6
    assert len(ALPHABET) >= 32
    assert CODE_LENGTH * math.log2(len(ALPHABET)) >= 30


def test_req_1_7_every_generated_code_has_6_characters_from_the_alphabet(
    session_factory: sessionmaker[Session],
) -> None:
    """movie-night-rooms 1.7"""
    generator = RoomCodeGenerator()
    with session_factory() as db, write_transaction(db):
        codes = [generator.generate(db) for _ in range(500)]
    assert CODE_LENGTH == 6
    for code in codes:
        assert len(code) == 6
        assert set(code) <= set(ALPHABET)
    assert len(set(codes)) > 490  # not constant; 500 random 30-bit codes virtually never repeat


def test_req_1_2_the_generator_draws_every_character_with_secrets_choice(
    monkeypatch: pytest.MonkeyPatch, session_factory: sessionmaker[Session]
) -> None:
    """movie-night-rooms 1.2"""
    calls: list[str] = []
    real_choice = secrets.choice

    def spy(alphabet: str) -> str:
        calls.append(alphabet)
        return real_choice(alphabet)

    monkeypatch.setattr(secrets, "choice", spy)
    generator = RoomCodeGenerator()  # picks up secrets.choice when it is built
    with session_factory() as db, write_transaction(db):
        generator.generate(db)
    assert calls == [ALPHABET] * CODE_LENGTH


def test_the_default_source_is_not_the_random_module(
    monkeypatch: pytest.MonkeyPatch, session_factory: sessionmaker[Session]
) -> None:
    import random

    def forbidden(*_args: object) -> str:
        raise AssertionError("the random module is not a cryptographically secure source")

    monkeypatch.setattr(random, "choice", forbidden)
    monkeypatch.setattr(random, "choices", forbidden)
    generator = RoomCodeGenerator()
    with session_factory() as db, write_transaction(db):
        assert len(generator.generate(db)) == CODE_LENGTH


# --- uniqueness ----------------------------------------------------------------------------


def test_req_1_8_a_code_already_used_by_a_room_is_drawn_again(
    session_factory: sessionmaker[Session],
) -> None:
    """movie-night-rooms 1.8"""
    generator = RoomCodeGenerator(_scripted(["AAAAAA", "BBBBBB", "CCCCCC"]))
    with session_factory() as db, write_transaction(db):
        _add_room(db, "AAAAAA")
        _add_room(db, "BBBBBB")
        code = generator.generate(db)
        _add_room(db, code)
    assert code == "CCCCCC"
    with session_factory() as db:
        codes = db.scalars(select(Room.code)).all()
        assert sorted(codes) == ["AAAAAA", "BBBBBB", "CCCCCC"]  # no two Rooms share a code


def test_the_generator_tries_1_plus_5_draws_and_accepts_the_last(
    session_factory: sessionmaker[Session],
) -> None:
    taken = [f"{c}{c}{c}{c}{c}{c}" for c in "12345"]  # 5 collisions
    assert MAX_CODE_REDRAWS == 5
    generator = RoomCodeGenerator(_scripted([*taken, "ZZZZZZ"]))
    with session_factory() as db, write_transaction(db):
        for code in taken:
            _add_room(db, code)
        assert generator.generate(db) == "ZZZZZZ"  # the 6th draw


def test_the_generator_gives_up_after_6_collisions_and_writes_nothing(
    session_factory: sessionmaker[Session],
) -> None:
    taken = [f"{c}{c}{c}{c}{c}{c}" for c in "123456"]
    drawn: list[str] = []
    scripted = _scripted([*taken, "ZZZZZZ"])  # a 7th draw would succeed, and must not happen

    def counting(alphabet: str) -> str:
        character = scripted(alphabet)
        drawn.append(character)
        return character

    generator = RoomCodeGenerator(counting)
    with session_factory() as db:
        with pytest.raises(RoomCodeUnavailableError), write_transaction(db):
            for code in taken:
                _add_room(db, code)
            generator.generate(db)
        assert len(drawn) == 6 * CODE_LENGTH  # exactly 6 draws
        assert _room_count(db) == 0  # the transaction was rolled back


def test_the_generator_refuses_to_run_outside_a_transaction(
    session_factory: sessionmaker[Session],
) -> None:
    with session_factory() as db, pytest.raises(RuntimeError, match="write_transaction"):
        RoomCodeGenerator().generate(db)


def test_a_code_of_a_room_is_free_again_once_the_room_is_deleted(
    session_factory: sessionmaker[Session],
) -> None:
    generator = RoomCodeGenerator(_scripted(["AAAAAA", "AAAAAA"]))
    with session_factory() as db:
        with write_transaction(db):
            _add_room(db, "AAAAAA")
        with write_transaction(db):
            db.execute(Room.__table__.delete())
        with write_transaction(db):
            assert generator.generate(db) == "AAAAAA"


# --- Matching ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("7KQ2MX", "7KQ2MX"),
        ("7kq2mx", "7KQ2MX"),
        ("7kQ2Mx", "7KQ2MX"),
        ("  7KQ2MX", "7KQ2MX"),
        ("7KQ2MX   ", "7KQ2MX"),
        (" 7kq2mx ", "7KQ2MX"),
        ("000000", "000000"),
    ],
)
def test_req_2_12_matching_ignores_case_and_surrounding_spaces(raw: str, expected: str) -> None:
    """movie-night-rooms 2.12"""
    assert match_room_code(raw) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "      ",
        "7KQ2M",  # too short
        "7KQ2MXX",  # too long
        "7KQ 2MX",  # interior space
        "7KQ2MI",  # I is not in the alphabet
        "7KQ2ML",  # L
        "7KQ2MO",  # O is not mapped to 0
        "7KQ2MU",  # U
        "7KQ2M-",
        "7KQ2M\n",  # only spaces are removed, not newlines
        "\t7KQ2MX",
        "7KQ2MX\r\n",
        "\x00" + "7KQ2M",
    ],
)
def test_req_2_12_a_malformed_code_gives_none(raw: str) -> None:
    """movie-night-rooms 2.12"""
    assert match_room_code(raw) is None


@pytest.mark.parametrize(
    "raw",
    [
        "ſſſſſſ",  # "ſ".upper() is "S"
        "ßßß",  # "ß".upper() is "SS": 3 characters would become 6
        "7KQ2Mſ",
        "7KQ2MX\u00a0",  # no-break space is not a space
        "\u00a07KQ2MX",
        "７ＫＱ２ＭＸ",  # full-width forms
        "7KQ2Mı",  # dotless i
    ],
)
def test_req_2_12_non_ascii_input_is_malformed(raw: str) -> None:
    """movie-night-rooms 2.12: uppercasing must not turn a wrong code into a right one."""
    assert match_room_code(raw) is None


def test_the_uppercase_of_these_inputs_would_have_matched() -> None:
    """Shows the danger that the non-ASCII rule guards against (the previous test)."""
    assert "ſſſſſſ".upper() == "SSSSSS"
    assert "ßßß".upper() == "SSSSSS"


def test_req_2_12_matching_finds_the_stored_room_in_every_spelling(engine: Engine) -> None:
    """movie-night-rooms 2.12"""
    with engine.begin() as conn:
        conn.execute(
            insert(Room).values(
                code="SKS2MX", state="collecting", created_at=NOW, last_activity_at=NOW
            )
        )
        other_id = conn.execute(
            insert(Room).values(
                code="7KQ2MX", state="collecting", created_at=NOW, last_activity_at=NOW
            )
        ).inserted_primary_key[0]

    def find(raw: str) -> int | None:
        code = match_room_code(raw)
        if code is None:
            return None
        with engine.connect() as conn:
            return conn.scalar(select(Room.id).where(Room.code == code))

    for spelling in ("7KQ2MX", "7kq2mx", "  7kQ2mX ", "7KQ2MX "):
        assert find(spelling) == other_id
    assert find("sks2mx") is not None
    assert find("sks2mx") != other_id
    # A wrong, non-ASCII spelling of the stored code "SKS2MX" finds no Room at all.
    assert find("ſkſ2mx") is None
    assert find("7KQ2MI") is None
    assert find("7KQ2M") is None


def test_generated_codes_are_found_again_by_matching(
    session_factory: sessionmaker[Session],
) -> None:
    generator = RoomCodeGenerator()
    with session_factory() as db:
        with write_transaction(db):
            code = generator.generate(db)
            _add_room(db, code)
        assert match_room_code(f" {code.lower()} ") == code
        stored = db.scalar(select(Room.id).where(Room.code == match_room_code(code.lower())))
        assert stored is not None
