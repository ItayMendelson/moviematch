"""Check that finished spec tasks are backed by passing tests.

Plan:
  1. Read a spec: its acceptance criteria (requirements.md) and tasks (tasks.md).
  2. Find the tests that cite those criteria, and run them.
  3. Judge each criterion of a task: passed, failed, deferred or missing,
     and print its text, so it can be compared with the tests that cite it.

Commands (run from the repository root):
  check_task.py specs                  consistency of the three specs, no code needed
  check_task.py task <spec> <task-id>  end-of-task check
  check_task.py trace [--write]        fill the Tests column of docs/TRACEABILITY.md

Only the standard library is used. pytest runs the backend tests.
"""

import argparse
import ast
import difflib
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

SPECS = {
    "taste": "taste-profile-and-recommendations",
    "rooms": "movie-night-rooms",
    "group": "group-recommendations-and-voting",
}
KIRO_HEADINGS = ("# Requirements Document", "## Requirements", "#### Acceptance Criteria")

# "- 7.1 Performance. [U] THE system ..." : the label before the tag is optional
CRITERION_LINE = re.compile(r"^- (\d+)\.(\d+) ((?:\w+\. )?\[\w\].*)$", re.M)
TASK_LINE = re.compile(r"^\s*- \[( |x|X|-)\](\*?) (\d+(?:\.\d+)?)\.? (.*)$")
REFS_LINE = re.compile(r"_Requirements: ([^_]+)_")
# "movie-night-rooms 3.2, 3.4" or "movie-night-rooms 3.1 to 3.10"
CITATION = re.compile(
    "(" + "|".join(SPECS.values()) + r")\s+(\d+\.\d+(?:\s*(?:,|and|to|-|–)\s*\d+\.\d+)*)"
)
# it('title'), test.describe('title') and it.each(table)('title')
TS_TITLE = re.compile(
    r"\b(?:it|test|describe)(?:\.\w+)*?(?:\.(?:each|for)\b.*?[)`])?\s*\(\s*(['\"`])((?:\\.|(?!\1).)*)\1", re.S
)
# Values that it.each fills in: %s, $name, ${name}
TITLE_PLACEHOLDER = re.compile(r"%[a-zA-Z#$]|\$\{[^}]*\}|\$[\w.#]+")

Criterion = tuple[int, int]


@dataclass
class Task:
    task_id: str
    title: str
    done: bool
    optional: bool
    refs: set[Criterion]


@dataclass
class Test:
    label: str  # shown in reports, e.g. backend/tests/test_rooms.py::test_req_3_2
    path: Path
    citations: set[tuple[str, Criterion]]
    result: str = "not run"  # passed | failed | skipped | not run


def name(criterion: Criterion) -> str:
    return f"{criterion[0]}.{criterion[1]}"


# 1. Specs

def spec_dir(root: Path, spec: str) -> Path:
    return root / ".kiro" / "specs" / SPECS.get(spec, spec)


def criterion_texts(root: Path, spec: str) -> dict[Criterion, str]:
    text = (spec_dir(root, spec) / "requirements.md").read_text(encoding="utf-8")
    return {(int(a), int(b)): wording.strip() for a, b, wording in CRITERION_LINE.findall(text)}


def read_criteria(root: Path, spec: str) -> set[Criterion]:
    return set(criterion_texts(root, spec))


def expand_refs(refs: str, criteria: set[Criterion]) -> tuple[set[Criterion], list[str]]:
    """Expand '1.2, 1.7–1.9, 3' to criteria, and list references that match nothing."""
    found, unknown = set(), []
    for part in (p.strip() for p in refs.split(",") if p.strip()):
        ends = re.split(r"\s*[–-]\s*", part)
        if len(ends) == 2 and "." in ends[0]:
            major, low = map(int, ends[0].split("."))
            high = int(ends[1].split(".")[-1])
            wanted = {(major, minor) for minor in range(low, high + 1)}
        elif "." in part:
            wanted = {tuple(map(int, part.split(".")))}
        else:  # a whole requirement
            wanted = {c for c in criteria if c[0] == int(part)} or {(int(part), 0)}
        unknown += [name(c) for c in sorted(wanted - criteria)]
        found |= wanted & criteria
    return found, unknown


def read_tasks(root: Path, spec: str, criteria: set[Criterion]) -> tuple[list[Task], list[str]]:
    tasks, unknown = [], []
    for line in (spec_dir(root, spec) / "tasks.md").read_text(encoding="utf-8").splitlines():
        if match := TASK_LINE.match(line):
            mark, star, task_id, title = match.groups()
            tasks.append(Task(task_id, title, mark in "xX", star == "*", set()))
        elif tasks and (refs := REFS_LINE.search(line)):
            found, bad = expand_refs(refs.group(1), criteria)
            tasks[-1].refs |= found
            unknown += [f"task {tasks[-1].task_id} cites missing {c}" for c in bad]
    return tasks, unknown


def belongs_to(task: Task, task_id: str) -> bool:
    """True for the task itself and for its subtasks."""
    return task.task_id == task_id or task.task_id.startswith(task_id + ".")


# 2. Tests

def citations_in(text: str) -> set[tuple[str, Criterion]]:
    cited = set()
    for spec, refs in CITATION.findall(text):
        refs = re.sub(r"(\d+\.\d+)\s*to\s*(\d+\.\d+)", r"\1-\2", refs).replace(" and ", ",")
        for part in refs.split(","):
            ends = [tuple(map(int, n.split("."))) for n in re.findall(r"\d+\.\d+", part)]
            if len(ends) == 2 and ends[0][0] == ends[1][0]:
                cited |= {(spec, (ends[0][0], m)) for m in range(ends[0][1], ends[1][1] + 1)}
            else:
                cited |= {(spec, end) for end in ends}
    return cited


def python_tests(root: Path) -> list[Test]:
    """Test functions that cite a criterion in their docstring."""
    tests = []
    for folder in (root / "backend" / "tests", root / "tests"):
        for path in sorted(folder.rglob("test_*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
            for owner, body in [("", tree.body)] + [(c.name, c.body) for c in classes]:
                for node in body:
                    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    cited = citations_in(ast.get_docstring(node) or "")
                    if node.name.startswith("test_") and cited:
                        parts = [p for p in (path.relative_to(root).as_posix(), owner, node.name) if p]
                        tests.append(Test("::".join(parts), path, cited))
    return tests


def frontend_tests(root: Path) -> list[Test]:
    """Vitest and Playwright tests, or describe blocks, that cite a criterion in their title."""
    tests = []
    for path in sorted((root / "frontend").rglob("*.[ts]*")):
        if "node_modules" in path.parts or not re.search(r"\.(test|spec)\.tsx?$", path.name):
            continue
        for _, raw_title in TS_TITLE.findall(path.read_text(encoding="utf-8")):
            title = re.sub(r"\\(.)", r"\1", raw_title)
            if cited := citations_in(title):
                tests.append(Test(f"{path.relative_to(root).as_posix()}::{title}", path, cited))
    return tests


def junit_results(report: Path) -> list[tuple[ET.Element, str]]:
    results = []
    for case in ET.parse(report).iter("testcase"):
        tags = {child.tag for child in case}
        result = "failed" if tags & {"failure", "error"} else "skipped" if "skipped" in tags else "passed"
        results.append((case, result))
    return results


def combine(results: list[str]) -> str:
    """One failure fails the test; otherwise one pass is enough (parametrized tests)."""
    for result in ("failed", "passed", "skipped"):
        if result in results:
            return result
    return "not run"


def run_pytest(root: Path, tests: list[Test], command: list[str]) -> str | None:
    """Run the given tests and store each result. Return an error text if pytest itself broke."""
    if not tests:
        return None
    cwd = root / "backend" if (root / "backend").is_dir() else root
    node_ids = []
    for test in tests:
        _, _, inside = test.label.partition("::")
        node_ids.append(f"{test.path.resolve()}::{inside}")
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "pytest.xml"
        done = subprocess.run(
            command + node_ids + ["-q", f"--junitxml={report}", "-o", "junit_family=xunit1"],
            cwd=cwd, capture_output=True, text=True,
        )
        if done.returncode not in (0, 1) or not report.exists():
            return (done.stdout + done.stderr).strip()[-2000:]
        cases = junit_results(report)
    for test in tests:
        function = test.label.rsplit("::", 1)[-1]
        test.result = combine([
            result for case, result in cases
            if case.get("name", "").split("[")[0] == function
            and test.path.resolve().as_posix().endswith(case.get("file", "?").replace("\\", "/"))
        ])
    return None


def reports_on(case: ET.Element, test: Test) -> bool:
    """True if a JUnit case is this frontend test, or is inside this describe block.

    Case names look like "block > title" (Vitest) or "block › title" (Playwright).
    """
    file = case.get("classname", "")
    if re.search(r"\.tsx?$", file) and not f"/{test.path.as_posix()}".endswith(f"/{file}"):
        return False
    title = test.label.split("::", 1)[1]
    pattern = ".+?".join(map(re.escape, TITLE_PLACEHOLDER.split(title)))
    return bool(re.search(rf"(?:^| [>›] ){pattern}(?:$| [>›] )", case.get("name", "")))


def read_reports(tests: list[Test], reports: list[Path]) -> None:
    """Take frontend results from JUnit files that Vitest or Playwright wrote."""
    cases = [pair for report in reports for pair in junit_results(report)]
    for test in tests:
        test.result = combine([result for case, result in cases if reports_on(case, test)])


def default_pytest(root: Path) -> list[str]:
    if shutil.which("uv") and (root / "backend" / "uv.lock").exists():
        return ["uv", "run", "pytest"]
    return [sys.executable, "-m", "pytest"]


# 3. Judgement

def judge(criterion: Criterion, spec: str, tests: list[Test], later: list[Task]) -> tuple[str, str]:
    """Return (status, detail) for one criterion of the task being checked.

    A criterion with no passing test is deferred, not missing, while another required
    open task still cites it. So the check is strict when the last such task closes.
    """
    citing = [t for t in tests if (spec, criterion) in t.citations]
    failed = [t.label for t in citing if t.result == "failed"]
    if failed:
        return "failed", ", ".join(failed)
    passed = [t.label for t in citing if t.result == "passed"]
    if passed:
        return "passed", ", ".join(passed)
    open_tasks = [t.task_id for t in later if criterion in t.refs]
    if open_tasks:
        return "deferred", "still open in task " + ", ".join(open_tasks)
    if citing:
        return "missing", "; ".join(f"{t.label} is {t.result}" for t in citing)
    return "missing", "no test cites it"


# Commands

def check_task(root: Path, spec: str, task_id: str, command: list[str], reports: list[Path]) -> tuple[bool, list[str]]:
    criteria = read_criteria(root, spec)
    tasks, unknown = read_tasks(root, spec, criteria)
    mine = [t for t in tasks if belongs_to(t, task_id)]
    if not mine:
        return False, [f"No task {task_id} in {spec}."]

    # Optional subtasks add no obligations unless one of them is what is being checked
    wanted = set().union(*[t.refs for t in mine if not t.optional or t.task_id == task_id])
    later = [t for t in tasks if not belongs_to(t, task_id) and not t.done and not t.optional]

    relevant = lambda test: any((spec, c) in test.citations for c in wanted)
    backend = [t for t in python_tests(root) if relevant(t)]
    frontend = [t for t in frontend_tests(root) if relevant(t)]
    if error := run_pytest(root, backend, command):
        return False, ["pytest could not run:", error]
    read_reports(frontend, reports)

    verdicts = {c: judge(c, spec, backend + frontend, later) for c in sorted(wanted)}
    counts = {s: sum(v[0] == s for v in verdicts.values()) for s in ("passed", "failed", "missing", "deferred")}
    ok = not counts["failed"] and not counts["missing"] and not unknown
    # PARTIAL: nothing is wrong, but some criteria are not proven by a test yet
    outcome = "FAIL" if not ok else "PARTIAL" if counts["deferred"] else "PASS"
    lines = [f"{spec} task {task_id}: {outcome}",
             ", ".join(f"{n} {s}" for s, n in counts.items())]
    texts = criterion_texts(root, spec)
    for c, (status, detail) in verdicts.items():
        lines += [f"  {status:8} {name(c)}  {detail}", f"           requirement: {texts[c]}"]
    return ok, lines + unknown


def check_specs(root: Path) -> tuple[bool, list[str]]:
    trace = (root / "docs" / "TRACEABILITY.md").read_text(encoding="utf-8")
    ok, lines = True, []
    for spec in SPECS.values():
        criteria = read_criteria(root, spec)
        tasks, problems = read_tasks(root, spec, criteria)
        covered = set().union(*[t.refs for t in tasks])
        required = set().union(*[t.refs for t in tasks if not t.optional])
        problems += [f"no task cites {name(c)}" for c in sorted(criteria - covered)]
        notes = [f"note: only optional tasks cite {name(c)}" for c in sorted(covered - required)]

        text = (spec_dir(root, spec) / "requirements.md").read_text(encoding="utf-8")
        headings = text.splitlines()
        problems += [f"requirements.md has no heading '{h}'" for h in KIRO_HEADINGS if h not in headings]

        section = trace.partition(f"## `{spec}`")[2].partition("\n## ")[0]
        rows = {int(n) for n in re.findall(r"^\| (\d+)\. ", section, re.M)}
        wanted = {c[0] for c in criteria}
        problems += [f"TRACEABILITY.md has no row for requirement {n}" for n in sorted(wanted - rows)]
        problems += [f"TRACEABILITY.md has a row for unknown requirement {n}" for n in sorted(rows - wanted)]

        ok = ok and not problems
        lines.append(f"{spec}: {len(criteria)} criteria, {len(tasks)} tasks, {len(problems)} problems")
        lines += [f"  {p}" for p in problems + notes]
    return ok, [f"spec check: {'PASS' if ok else 'FAIL'}"] + lines


def fill_traceability(root: Path, write: bool) -> tuple[bool, list[str]]:
    """List, per requirement, the test files that cite it. This records citations, not results."""
    path = root / "docs" / "TRACEABILITY.md"
    old = path.read_text(encoding="utf-8").splitlines(keepends=True)
    tests = python_tests(root) + frontend_tests(root)
    new, spec = [], None
    for line in old:
        if heading := re.match(r"## `([\w-]+)`", line):
            spec = heading.group(1)
        row = re.match(r"(\| (\d+)\. .*\|)[^|]*\|\s*$", line)
        if spec and row:
            files: dict[str, set[Criterion]] = {}
            for test in tests:
                for cited_spec, criterion in test.citations:
                    if cited_spec == spec and criterion[0] == int(row.group(2)):
                        files.setdefault(test.path.name, set()).add(criterion)
            cell = "; ".join(f"`{f}` ({', '.join(map(name, sorted(c)))})" for f, c in sorted(files.items()))
            if cell:
                line = f"{row.group(1)} {cell} |\n"
        new.append(line)

    diff = list(difflib.unified_diff(old, new, "TRACEABILITY.md", "TRACEABILITY.md (new)"))
    if not diff:
        return True, ["Tests column is already up to date."]
    if write:
        path.write_text("".join(new), encoding="utf-8")
        return True, ["Tests column written."]
    return True, ["".join(diff), "Nothing written. Run again with --write after approval."]


def code_version(root: Path) -> str:
    """The commit the run was made on, and whether there were uncommitted changes on top of it."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True).stdout.strip()

    commit = git("rev-parse", "--short", "HEAD") or "unknown"
    changes = git("status", "--porcelain", "--", ".", ":(exclude)docs/SKILL-EVIDENCE.md")
    return f"commit {commit}" + (" with uncommitted changes" if changes else "")


def log_evidence(root: Path, command_line: str, lines: list[str]) -> None:
    """Append this run to the evidence log that the Skill milestone asks for."""
    path = root / "docs" / "SKILL-EVIDENCE.md"
    if not path.exists():
        path.write_text("# Evidence of use: task-done-check\n", encoding="utf-8")
    entry = [f"\n## {datetime.now():%Y-%m-%d %H:%M}, {code_version(root)}",
             f"`check_task.py {command_line}`", "", "```", *lines, "```", ""]
    with path.open("a", encoding="utf-8") as log:
        log.write("\n".join(entry))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path("."), help="repository root")
    parser.add_argument("--log", action="store_true", help="append the result to docs/SKILL-EVIDENCE.md")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("specs")
    task = commands.add_parser("task")
    task.add_argument("spec", choices=[*SPECS, *SPECS.values()])
    task.add_argument("task_id")
    task.add_argument("--junit", type=Path, action="append", default=[], help="frontend JUnit report")
    task.add_argument("--pytest", help='pytest command, e.g. "uv run pytest"')
    trace = commands.add_parser("trace")
    trace.add_argument("--write", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()

    if args.command == "specs":
        ok, lines = check_specs(root)
    elif args.command == "trace":
        ok, lines = fill_traceability(root, args.write)
    else:
        command = args.pytest.split() if args.pytest else default_pytest(root)
        ok, lines = check_task(root, SPECS.get(args.spec, args.spec), args.task_id, command, args.junit)

    print("\n".join(lines))
    if args.log:
        log_evidence(root, " ".join(a for a in sys.argv[1:] if a != "--log"), lines)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
