---
inclusion: auto
name: testing-approach
description: MovieMatch testing standards. Use when writing requirements or acceptance criteria, designing features, planning tasks, implementing or reviewing code, or writing tests. Covers unit, integration and end-to-end tests, mocking the external movie provider, test data, and traceability between requirements and tests.
---

# Testing Approach

Tests prove that requirements are met. The course credits tests that trace to acceptance criteria and catch realistic faults. A high test count earns nothing on its own.

## During requirements and design

- Write every acceptance criterion so that a test can check it objectively. "Shows 1–2 Inspiration Movies" is testable; "easy to pick movies" is not.
- Give each requirement a unique ID, for example `3.2`, so that tests can reference it.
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

- **Every business rule in `product.md`.** In particular: Skip never lowers a score; a Participant must have 1–2 Inspiration Movies (test 0, 1, 2 and 3); a Guest's input affects the Group Recommendation; only Participants can act in a Room.
- **Ranking determinism and properties:** the same inputs always produce the same order; no Participant's input is ignored (BR-7); a `skip` never changes a score (BR-3); ordering is stable for equal inputs.
- **Negative paths:** invalid Room Code, full Room, 0 or 3 Inspiration Movies, non-Host closing voting, duplicate Votes, malformed input.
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
  def test_req_3_2_rejects_third_inspiration_movie(): ...
  ```
- Each spec's `tasks.md` lists the tests that a task adds or updates.
- The final submission needs a summary that maps important requirements to their tests. Keep the IDs consistent so it can be generated easily.

## Reviewing AI-generated tests

- A team member reviews every AI-generated test before merging.
- Assertions must be derived from the requirement. They must not be copied from what the current code happens to return.
- Check that each important test fails when the behavior breaks. For example, temporarily break the rule and confirm the test turns red.
- Reject tests that only check that the code runs, or that mock the very function under test.

## Running and reporting
- Before every commit run: `ruff`, `mypy`, `pytest` (backend); `eslint`, `vitest` (frontend). CI, if added, runs the same commands.
- Tests are deterministic: no wall-clock time or randomness without injection.
- Report real results only. Never claim a test or review that was not run.

- Each side runs with one documented command, which goes in the README once the stack is set up.
- Tests must pass before a merge to `main`.
- Record the test results for the Beta and Final milestones. Track found defects and their fixes in the team's task tool. That tool is still Open; see `structure.md`.
