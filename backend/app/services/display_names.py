"""The character rule for display names, shared by Registered Users and Guests (D-65).

Control characters (Unicode category Cc, for example NUL, newline and DEL) and surrogates (Cs)
are refused. A lone surrogate cannot be encoded for the database, and a NUL breaks the length
CHECK of `participants`, so either would later be a 500. Every other character is allowed,
including Hebrew, accented letters and emoji.
"""

import unicodedata

FORBIDDEN_CATEGORIES = frozenset({"Cc", "Cs"})


def has_forbidden_characters(name: str) -> bool:
    return any(unicodedata.category(char) in FORBIDDEN_CATEGORIES for char in name)
