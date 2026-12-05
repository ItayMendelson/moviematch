---
inclusion: auto
name: testing-approach
description: MovieMatch testing standards. Use when writing requirements or acceptance criteria, designing features, planning tasks, implementing or reviewing code, or writing tests. Covers unit, integration and end-to-end tests, mocking the external movie provider, test data, and traceability between requirements and tests.
---

# Testing Approach

Tests prove that requirements are met. The course credits tests that trace to acceptance criteria and catch realistic faults. A high test count earns nothing on its own.

## During requirements and design

- Write every acceptance criterion so that a test can check it objectively. "Rejects a third Inspiration Movie" is testable; "easy to pick movies" is not.
- Give each requirement a unique ID in the format from `structure.md`, for example `R3.2`, so that tests can reference it.
- For each feature, the design names which requirements are covered by unit, integration and end-to-end tests.

## Test levels

| Level | What it covers | Tool (Proposed) |
| --- | --- | --- |
| Unit | Ranking functions, business rules, validation. Pure functions with no network or database. | pytest |
| Integration | Backend API endpoints with a temporary test database and a mocked movie provider | pytest + FastAPI test client |
| Frontend component | Key UI behavior: rating buttons, the voting panel, error states | Vitest + Testing Library |
| End-to-end | One or two main user journeys in a real browser | Playwright (Proposed, if time allows) |

Tools are proposed together with the stack in `tech.md`, and they change if the stack changes.

## What must be tested

- **Every Confirmed business rule in `product.md`.** In particular: Skip never lowers a score (BR-3); a Guest's Session Preference affects the Group Recommendation, including a Preferred Genre (BR-7); only Participants can act in a Room.
- **Session Preference submission (BR-6), Confirmed:**

  | Scenario | Expected |
  | --- | --- |
  | One Inspiration Movie | Valid |
  | Two Inspiration Movies | Valid |
  | Three Inspiration Movies | Invalid |
  | A Preferred Genre, no Inspiration Movies | Valid. Zero Inspiration Movies is not an error when a Preferred Genre is given. |
  | Neither Inspiration Movies nor a Preferred Genre at submission | Invalid |
  | Inspiration Movies and a Preferred Genre together | **Open.** Write no test until Requirements decides. |

- **Ranking determinism and properties:** the same inputs always produce the same order; no Participant's input is ignored (BR-7); a `skip` never changes a score (BR-3); ordering is stable for equal inputs.
- **Negative paths (Confirmed rules):** invalid Room Code, an invalid Session Preference (see the table), malformed input, a non-Participant acting in a Room.
- **Proposed or Open rules:** full Room (BR-13), non-Host closing voting and duplicate or changed Votes (BR-14, BR-15). Plan these tests only after Requirements fixes the rule. Do not encode a proposed value as a test expectation before then.
- **Failure paths:** invalid input, an unauthorized user, an expired or closed Room, and provider timeouts and errors.
- **Boundaries** defined in requirements, such as limits, counts and expiry times.

## Mocking the external movie provider

- **Automated tests never call the real provider.** Real calls make tests slow, flaky, rate-limited and dependent on an API key.
- Mock at the provider adapter boundary (see `movie-data-api.md`). Unit and integration tests receive MovieMatch `Movie` objects or recorded sample responses.
- Fixtures are small, hand-made or trimmed samples stored under `tests/fixtures/`. Do not commit bulk provider data or images.
- Test the adapter's own handling of timeouts, HTTP 429, missing fields and malformed responses with mocked HTTP responses.

## Traceability

- Each test references the requirement it verifies, in its name or docstring.
  ```python
  def test_r3_2_rejects_third_inspiration_movie(): ...
  def test_r3_4_accepts_preferred_genre_without_inspiration_movies(): ...
  ```
- Each spec's `tasks.md` lists the tests that a task adds or updates.
- The final submission needs a summary that maps important requirements to their tests. Keep the IDs consistent so it can be generated easily.

## Reviewing AI-generated tests

- A team member reviews every AI-generated test before merging.
- Assertions must be derived from the requirement. They must not be copied from what the current code happens to return.
- Check that each important test fails when the behavior breaks. For example, temporarily break the rule and confirm the test turns red.
- Reject tests that only check that the code runs, or that mock the very function under test.

## Running and reporting
- **Code changes:** once the relevant implementation and tooling exist, run the code tests, linting and type-checking before each commit: `ruff`, `mypy` and `pytest` (backend), `eslint` and `vitest` (frontend), all Proposed. Tests must pass before a merge to `main`. CI, if added, runs the same commands.
- **Documentation-only changes** (for example during the Steering milestone) do not require running application tests that do not exist yet. They still need human review (see `workflow.md`).
- Tests are deterministic: no wall-clock time or randomness without injection.
- Report real results only. Never claim a test or review that was not run.
- Each side runs with one documented command, which goes in the README once the stack is set up.
- Record the test results for the Beta and Final milestones. Track found defects and their fixes in the team's task tool. That tool is still Open; see `workflow.md`.
