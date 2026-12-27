---
name: task-done-check
description: Check that a finished spec task is backed by passing tests that really verify its acceptance criteria. Use after a task in .kiro/specs/*/tasks.md is implemented, before opening its pull request, and before a course milestone to check spec consistency and fill the Tests column of docs/TRACEABILITY.md.
---

# Task done check

The Definition of done in `.kiro/steering/workflow.md` asks for passing tests for a task's
acceptance criteria. This skill checks that with a script instead of by memory.

## When to use

| Moment | Command (from the repository root) |
| --- | --- |
| A spec task was just implemented, or before its pull request | `task <spec> <task-id>` |
| A spec, plan or traceability file changed | `specs` |
| Before the Beta and Final milestones | `specs`, then `trace` |

All commands run through the script, with `--log` so that each run is kept as evidence:

```bash
uv run python .kiro/skills/task-done-check/scripts/check_task.py --log task taste 6.1
uv run python .kiro/skills/task-done-check/scripts/check_task.py --log specs
uv run python .kiro/skills/task-done-check/scripts/check_task.py trace
```

`<spec>` is `taste`, `rooms` or `group` (or the full folder name).
For frontend tests, first write a JUnit report with Vitest or Playwright and pass it with
`--junit <file>`. Without a report they count as not run.

## How a test counts

A test counts for a criterion only when it cites the spec folder and criterion, as in
`testing-approach.md`: in the docstring (Python), or in the title of the test or its
`describe` block (TypeScript).

```python
def test_req_3_2_rejects_third_inspiration_movie():
    """movie-night-rooms 3.2"""
```

## Reading the result

| Outcome | Meaning | What to do |
| --- | --- | --- |
| `PASS` | Every criterion of the task has a passing test | Report it |
| `PARTIAL` | Some criteria are `deferred`: no passing test yet, and a later open task still cites them | Report them as not yet verified |
| `FAIL` | A test fails, or the last task citing a criterion has no passing test | Say which criteria, and do not call the task done |

Report the script output as it is. Never state a result that was not run.

## Compare each requirement with its test

The script only knows that a test cites a number. An empty test with the right number passes it.
So after every `task` run, for each criterion that has a citing test:

1. Read the `requirement:` line under the criterion.
2. Open the citing test and read what it sets up, does and asserts.
3. Judge it, and give a one-line reason:

| Verdict | Meaning |
| --- | --- |
| `COVERS` | The test would fail if the required behavior were broken: trigger, condition and response are all checked |
| `PARTLY` | Some of the requirement is checked. Say what is missing |
| `DOES NOT COVER` | The test would still pass without the required behavior |

A criterion with no citing test gets no verdict: the script already reports it.

Add the verdicts under the script output, never change the script's own result, and do not call
the task done while any criterion is `DOES NOT COVER`. These verdicts are your judgment, not a
test result, and a person still reviews them in the pull request. Append them to the run's entry
in `docs/SKILL-EVIDENCE.md` under the heading `Agent review`.

## Rules

- Do not add a citation to a test that does not actually verify that criterion.
- Do not delete, skip or weaken a test to get `PASS`. Fix the code, or ask the team.
- A citation shows which test claims a criterion, not that the test is good. A person still
  reviews the test (`testing-approach.md`, Reviewing AI-generated tests).

## Permissions and safety

- The script reads the specs and tests and runs the project's local `pytest`. It uses no
  network access and no secrets of its own.
- It writes only `docs/SKILL-EVIDENCE.md`, and only with `--log`.
- `trace` shows a diff. Run `trace --write` only after a team member approves the diff.

## Maintenance

The script depends on three formats: criterion lines in `requirements.md`, checkbox tasks with
`_Requirements: ..._` in `tasks.md`, and the citation convention above. If one changes, update
the script and run its tests:

```bash
uv run --with pytest python -m pytest .kiro/skills/task-done-check/scripts
```
