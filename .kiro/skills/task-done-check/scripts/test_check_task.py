"""Tests of the checker itself, on a tiny synthetic repository.

Run: uv run --with pytest python -m pytest .kiro/skills/task-done-check/scripts
"""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).with_name("check_task.py")
SPEC = "movie-night-rooms"

FRONTEND_TESTS = f"""
it('{SPEC} 1.1 code', () => {{}})
it('{SPEC} 1.2 code is unique', () => {{}})
it.each([[1, 2], [3, 4]])('{SPEC} 1.3 case %i of %i', () => {{}})
describe('{SPEC} 1.4', () => {{ it('works', () => {{}}) }})
"""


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


# specs, on a copy of the smallest valid repository

def make_specs_repo(root: Path) -> Path:
    trace = ""
    for spec in ("taste-profile-and-recommendations", SPEC, "group-recommendations-and-voting"):
        folder = root / ".kiro" / "specs" / spec
        folder.mkdir(parents=True)
        (folder / "requirements.md").write_text(
            "# Requirements Document\n## Requirements\n#### Acceptance Criteria\n"
            "- 1.1 [U] THE system SHALL a.\n", encoding="utf-8")
        (folder / "tasks.md").write_text("- [ ] 1. Build\n  - _Requirements: 1.1_\n", encoding="utf-8")
        trace += f"## `{spec}`\n\n| Requirement | Tests |\n| --- | --- |\n| 1. Title | |\n\n"
    (root / "docs").mkdir()
    (root / "docs" / "TRACEABILITY.md").write_text(trace, encoding="utf-8")
    return root


def run_command(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *args], capture_output=True, text=True)


def test_specs_passes_on_consistent_specs(tmp_path):
    done = run_command(make_specs_repo(tmp_path), "specs")
    assert done.returncode == 0, done.stdout
    assert "spec check: PASS" in done.stdout


@pytest.mark.parametrize("file, old, new, problem", [
    ("requirements.md", "## Requirements\n", "", "has no heading '## Requirements'"),
    ("requirements.md", "- 1.1", "- 1.2 [U] THE system SHALL b.\n- 1.1", "no task cites 1.2"),
    ("tasks.md", "1.1_", "1.1, 1.9_", "task 1 cites missing 1.9"),
    ("requirements.md", "- 1.1", "- 2.1 [U] THE system SHALL b.\n- 1.1", "no row for requirement 2"),
])
def test_specs_reports_each_inconsistency(tmp_path, file, old, new, problem):
    path = make_specs_repo(tmp_path) / ".kiro" / "specs" / SPEC / file
    path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    done = run_command(tmp_path, "specs")
    assert done.returncode == 1
    assert problem in done.stdout


def test_trace_writes_only_with_write(tmp_path):
    root = make_specs_repo(tmp_path)
    (root / "backend" / "tests").mkdir(parents=True)
    (root / "backend" / "tests" / "test_rooms.py").write_text(body("assert True"), encoding="utf-8")
    trace = root / "docs" / "TRACEABILITY.md"
    before = trace.read_text(encoding="utf-8")

    shown = run_command(root, "trace")
    assert "+| 1. Title | `test_rooms.py` (1.1) |" in shown.stdout
    assert trace.read_text(encoding="utf-8") == before

    run_command(root, "trace", "--write")
    assert trace.read_text(encoding="utf-8").count("`test_rooms.py` (1.1)") == 1


def test_log_records_the_commit_and_uncommitted_changes(tmp_path):
    root = make_specs_repo(tmp_path)
    git = ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
    for args in (["init", "-q"], ["add", "."], ["commit", "-qm", "start"]):
        subprocess.run([*git, *args], cwd=root, check=True)
    evidence = root / "docs" / "SKILL-EVIDENCE.md"

    run_command(root, "--log", "specs")
    run_command(root, "--log", "specs")
    assert "`check_task.py --root" in evidence.read_text(encoding="utf-8")
    assert "uncommitted" not in evidence.read_text(encoding="utf-8")

    (root / "new.py").write_text("", encoding="utf-8")
    run_command(root, "--log", "specs")
    assert evidence.read_text(encoding="utf-8").count("with uncommitted changes") == 1


# Frontend reports. Separators: " > " in Vitest, " › " in Playwright

def run_frontend(root: Path, cases: str) -> str:
    make_repo(root, "")
    spec = root / ".kiro" / "specs" / SPEC
    (spec / "requirements.md").write_text(
        "".join(f"- 1.{n} [U] THE system SHALL {n}.\n" for n in range(1, 5)), encoding="utf-8")
    (spec / "tasks.md").write_text("- [ ] 1. Build\n  - _Requirements: 1_\n", encoding="utf-8")
    tests = root / "frontend" / "tests"
    tests.mkdir(parents=True)
    (tests / "room.test.ts").write_text(FRONTEND_TESTS, encoding="utf-8")
    report = root / "report.xml"
    report.write_text(f"<testsuites><testsuite>{cases}</testsuite></testsuites>", encoding="utf-8")
    return run_command(root, "task", "rooms", "1", "--junit", str(report)).stdout


def case(title: str, inside: str = "", file: str = "tests/room.test.ts") -> str:
    return f'<testcase classname="{file}" name="{title}">{inside}</testcase>'


@pytest.mark.parametrize("separator", ["&gt;", "›"])
def test_frontend_results_match_whole_titles(tmp_path, separator):
    output = run_frontend(tmp_path, "".join([
        case(f"{SPEC} 1.1 code"),
        case(f"{SPEC} 1.1 code is slow", "<failure/>"),
        case(f"Room {separator} {SPEC} 1.2 code is unique", "<failure/>"),
        case(f"{SPEC} 1.3 case 1 of 2"),
        case(f"{SPEC} 1.4 {separator} works"),
    ]))
    for expected in ("passed   1.1", "failed   1.2", "passed   1.3", "passed   1.4"):
        assert expected in output


def test_frontend_result_from_another_file_does_not_count(tmp_path):
    output = run_frontend(tmp_path, case(f"{SPEC} 1.1 code", file="tests/other.test.ts"))
    assert "missing  1.1" in output
    assert "is not run" in output
