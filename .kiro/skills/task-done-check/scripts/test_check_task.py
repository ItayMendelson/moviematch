"""Tests of the checker itself, on a tiny synthetic repository.

Run: python -m pytest .kiro/skills/task-done-check/scripts
"""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("check_task.py")
SPEC = "movie-night-rooms"


def make_repo(root: Path, test_body: str) -> Path:
    spec = root / ".kiro" / "specs" / SPEC
    spec.mkdir(parents=True)
    (spec / "requirements.md").write_text(
        "- 1.1 [E] WHEN a THE system SHALL b.\n- 1.2 [U] THE system SHALL c.\n", encoding="utf-8")
    (spec / "tasks.md").write_text(
        "- [ ] 1. Build rooms\n  - _Requirements: 1.1, 1.2_\n"
        "- [ ] 2. Harden rooms\n  - _Requirements: 1.2_\n", encoding="utf-8")
    tests = root / "backend" / "tests"
    tests.mkdir(parents=True)
    (tests / "test_rooms.py").write_text(test_body, encoding="utf-8")
    return root


def run(root: Path, task_id: str) -> subprocess.CompletedProcess:
    command = [sys.executable, str(SCRIPT), "--root", str(root), "task", "rooms", task_id]
    return subprocess.run(command, capture_output=True, text=True)


def body(statement: str, decorator: str = "") -> str:
    return f'import pytest\n\n{decorator}def test_req_1_1():\n    """{SPEC} 1.1"""\n    {statement}\n'


def test_passing_test_passes_and_shared_criterion_is_deferred(tmp_path):
    done = run(make_repo(tmp_path, body("assert True")), "1")
    assert done.returncode == 0, done.stdout
    assert "task 1: PARTIAL" in done.stdout
    assert "1 passed, 0 failed, 0 missing, 1 deferred" in done.stdout


def test_each_criterion_is_printed_with_its_wording(tmp_path):
    done = run(make_repo(tmp_path, body("assert True")), "1")
    assert "requirement: [E] WHEN a THE system SHALL b." in done.stdout
    assert "requirement: [U] THE system SHALL c." in done.stdout


@pytest.mark.parametrize("source, status", [
    (body("assert False"), "failed"),
    (body("assert True", "@pytest.mark.skip\n"), "missing"),
    ("def test_nothing():\n    assert True\n", "missing"),
])
def test_unproven_criterion_fails_the_task(tmp_path, source, status):
    done = run(make_repo(tmp_path, source), "1")
    assert done.returncode == 1
    assert f"{status:8} 1.1" in done.stdout


def test_last_task_that_cites_a_criterion_needs_its_test(tmp_path):
    root = make_repo(tmp_path, body("assert True"))
    tasks = root / ".kiro" / "specs" / SPEC / "tasks.md"
    tasks.write_text(tasks.read_text(encoding="utf-8").replace("- [ ] 1.", "- [x] 1."), encoding="utf-8")
    done = run(root, "2")
    assert done.returncode == 1
    assert "missing  1.2" in done.stdout
