"""Session tokens are random 256-bit values, stored only as SHA-256 hashes (D-33)."""

import base64
import hashlib

from app.core.auth import hash_token, new_token


def test_token_has_256_bits() -> None:
    token = new_token()
    raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4))
    assert len(raw) == 32


def test_tokens_differ() -> None:
    assert len({new_token() for _ in range(100)}) == 100


def test_hash_is_sha256_hex() -> None:
    assert hash_token("abc") == hashlib.sha256(b"abc").hexdigest()
    assert len(hash_token(new_token())) == 64
