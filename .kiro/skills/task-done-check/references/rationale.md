# Why this skill

**Recurring task.** Every implementation task ends with the same question: is each acceptance
criterion it cites proven by a passing test that really checks it? The three plans hold dozens of such tasks over
195 criteria.

**Why a custom skill.** The check depends on this project's own formats (spec folders, criterion
numbers, `_Requirements:_` lines, the citation convention). The earlier consistency check behind
`docs/DECISIONS.md` F-37 used a script that is not in the repository.

**Alternatives considered.**
- A skill for writing EARS requirements (the earlier plan): the requirements are already
  written, so it would see little use.
- A skill that implements a task: Kiro already runs spec tasks, so it would add little.

**How it is integrated.** A `PostTaskExec` hook asks for it after each spec task, and the
Definition of done in `workflow.md` requires it before a pull request.

**Limits.** The hook cannot block a task from being marked complete, so the gate is the
Definition of done and the pull request review. The script checks citations and test results.
Whether a test verifies its requirement is judged by the agent, which may be reviewing tests it
wrote itself, so a person still reviews the verdicts.

**Evidence of use.** `docs/SKILL-EVIDENCE.md`, appended by the script on each `--log` run.
