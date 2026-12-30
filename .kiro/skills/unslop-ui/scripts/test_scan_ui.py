"""Tests of the scan itself.

Run: uv run --with pytest python -m pytest .kiro/skills/unslop-ui/scripts
"""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("scan_ui.py")


def run(*paths: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, paths)],
                          capture_output=True, text=True, encoding="utf-8")


def scan_text(folder: Path, name: str, text: str) -> subprocess.CompletedProcess:
    path = folder / name
    path.write_text(text, encoding="utf-8")
    return run(path)


@pytest.mark.parametrize("name, code, expected", [
    ("a.css", ".a { background: linear-gradient(red, blue); }", "gradient"),
    ("a.css", ".a { color: #D7263D; }", "color value"),
    ("a.tsx", "<div style={{ color: '#fff' }} />", "color value"),
    ("a.css", ".a { box-shadow: 0 2px 4px black; }", "shadow"),
    ("a.css", ".a { border-left: 4px solid red; }", "left border"),
    ("a.css", ".a { font-size: 12px; }", "small text"),
    ("a.tsx", "<p style={{ fontSize: 11 }} />", "small text"),
    ("a.css", ".a { text-transform: uppercase; }", "capitals"),
    ("a.css", ".a { animation: pulse 2s infinite; }", "endless motion"),
    ("a.tsx", "<Sparkles />", "sparkles or arrow"),
    ("a.tsx", "<span>🎬</span>", "emoji"),
    ("a.tsx", "<p>2014 · Comedy</p>", "separator"),
    ("a.tsx", "<p>Seamless movie nights</p>", "marketing word"),
    ("a.tsx", "<button>Submit</button>", "vague text"),
    ("a.css", "@import url(https://fonts.googleapis.com/css2);", "remote font"),
])
def test_pattern_is_found(tmp_path, name, code, expected):
    done = scan_text(tmp_path, name, code)
    assert done.returncode == 1
    assert f"{name}:1: {expected} (" in done.stdout


@pytest.mark.parametrize("name, code", [
    ("a.css", ".a { color: var(--color-text); font-size: 13px; box-shadow: none; }"),
    ("a.css", ".a { font-size: 1.5rem; border-left: 0; }"),
    ("a.css", ".a { font-size: 120px; }"),
    ("a.tsx", "<button>Submit Session Preference</button>"),
    ("a.tsx", "<a href='#add'>Rate more Movies</a>"),
    ("a.tsx", "// a note — with a dash\n<p>2014, Comedy</p>"),
    ("tokens.css", ":root { --color-cta: #D7263D; }"),
])
def test_good_code_has_no_hits(tmp_path, name, code):
    done = scan_text(tmp_path, name, code)
    assert done.returncode == 0, done.stdout
    assert "ui scan: 0 hits in 1 files" in done.stdout


def test_line_number_is_right_after_a_long_comment(tmp_path):
    done = scan_text(tmp_path, "a.css", "/* one\ntwo\nthree */\n.a { color: #fff; }")
    assert "a.css:4: color value" in done.stdout


def test_folder_scan_skips_tests_and_packages(tmp_path):
    packages = tmp_path / "node_modules"
    packages.mkdir()
    for path in (packages / "x.css", tmp_path / "Room.test.tsx", tmp_path / "Room.tsx"):
        path.write_text("<Sparkles />", encoding="utf-8")
    done = run(tmp_path)
    assert "ui scan: 1 hits in 1 files" in done.stdout


def test_missing_path_is_an_error_not_a_clean_result(tmp_path):
    done = run(tmp_path / "missing.tsx")
    assert done.returncode == 2
    assert "no such file" in done.stdout
