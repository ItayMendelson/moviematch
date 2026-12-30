"""Find code patterns that often make a screen look AI-generated.

Usage (from the repository root):
  scan_ui.py <file or folder> [...]

A hit is a question to answer, not always a mistake. The scan reads files only.
Exit code: 0 no hits, 1 hits found, 2 a path does not exist or holds no UI file.
Only the standard library is used.
"""

import re
import sys
from pathlib import Path

UI_FILES = {".ts", ".tsx", ".css"}
TOKENS_FILE = "tokens.css"  # the one place where colors may be written as values
COMMENTS = re.compile(r"/\*.*?\*/|(?<![:\w])//[^\n]*", re.S)

CHECKS = [
    ("gradient", "flat color only", r"gradient\("),
    ("color value", "use a token from tokens.css", r"(?<!href=[\"'])#[0-9a-fA-F]{3,8}\b(?=\s*[;,)\"'`!]|\s*$)|\b(?:rgb|hsl)a?\("),
    ("shadow", "surfaces are flat, without elevation", r"(?:box|text)-?shadow\s*:(?!\s*[\"']?none)|boxShadow|textShadow"),
    ("left border", "no colored edge on cards or rows", r"border-(?:left|inline-start)\s*:(?!\s*(?:0|none))|borderLeft\b"),
    ("small text", "labels under 13 px are not used", r"font-?size\s*:\s*[\"']?(?:\d|1[0-2])(?:\.\d+)?(?:px|\b(?![.%\w]))"),
    ("capitals", "no eyebrow labels", r"text-?transform\s*:\s*[\"']?uppercase"),
    ("endless motion", "motion only answers the user", r"animation[^;\n]*\binfinite\b"),
    ("sparkles or arrow", "no sparkles icon, no arrows on buttons", r"\bSparkles?(?:Icon)?\b|\bArrowRight(?:Icon)?\b|[→✨]"),
    ("emoji", "emoji are not icons", r"[\U0001F300-\U0001FAFF]"),
    ("separator", "use space, a new line or a comma", r"[·—]|&(?:middot|mdash);"),
    ("marketing word", "plain copy", r"\b(?:seamless(?:ly)?|effortless(?:ly)?|elevate|unlock|reimagined|powerful|curated|"
                                     r"supercharge|game-changing|cutting-edge)\b"),
    ("vague text", "name the cause or the action", r"\bOops\b|Something went wrong|>\s*(?:Submit|OK|Confirm)\s*<"),
    ("remote font", "fonts are self-hosted", r"fonts\.(?:googleapis|gstatic)\.com"),
]
CHECKS = [(name, hint, re.compile(pattern, re.I)) for name, hint, pattern in CHECKS]


def find_files(paths: list[str]) -> list[Path]:
    """UI source files under the given paths, without tests."""
    files = set()
    for path in map(Path, paths):
        if not path.exists():
            raise FileNotFoundError(f"no such file or folder: {path}")
        files.update([path] if path.is_file() else path.rglob("*"))
    return sorted(f for f in files if f.is_file() and f.suffix in UI_FILES
                  and "node_modules" not in f.parts and ".test." not in f.name)


def scan(path: Path) -> list[str]:
    """One line of output for each hit in a file."""
    text = path.read_text(encoding="utf-8")
    # Blank out comments but keep line breaks, so that line numbers stay right.
    text = COMMENTS.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)
    hits = []
    for number, line in enumerate(text.splitlines(), start=1):
        for name, hint, pattern in CHECKS:
            if name == "color value" and path.name == TOKENS_FILE:
                continue
            if pattern.search(line):
                hits.append(f"{path}:{number}: {name} ({hint}): {line.strip()[:100]}")
    return hits


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 2
    try:
        files = find_files(paths)
    except FileNotFoundError as error:
        print(error)
        return 2
    if not files:
        print("no .ts, .tsx or .css files found")
        return 2
    hits = [hit for path in files for hit in scan(path)]
    print(*hits, sep="\n", end="\n" if hits else "")
    print(f"ui scan: {len(hits)} hits in {len(files)} files")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
