---
inclusion: auto
name: testing-approach
description: MovieMatch testing standards. Use when writing requirements or acceptance criteria, designing features, planning tasks, implementing or reviewing code, or writing tests. Covers unit, integration and end-to-end tests, mocking the Movie Data Provider, test data, and traceability between requirements and tests.
---

# Testing Approach

Tests prove that requirements are met. The course credits tests that trace to acceptance criteria and catch realistic faults. A high test count earns nothing on its own.

## During requirements and design

- Write every acceptance criterion so that a test can check it objectively. "Rejects a third Inspiration Movie" is testable; "easy to pick movies" is not.
- Use Kiro's native numbering (see `structure.md`): `Requirement N`, with acceptance criteria numbered `N.M`. Requirement numbers restart in every spec, so a test cites the spec folder together with the criterion, for example `movie-night-rooms 3.2`.
- For each feature, the design names which requirements are covered by unit, integration and end-to-end tests.

## Test levels

| Level | What it covers | Tool |
| --- | --- | --- |
| Unit | Ranking functions, business rules, validation. Pure functions with no network or database. | pytest, with Hypothesis for property-based tests (D-37) |
| Integration | Backend API endpoints with a temporary test database and a mocked Movie Data Provider | pytest + FastAPI test client |
| Frontend component | Key UI behavior: rating buttons, the voting panel, error states | Vitest + Testing Library |
| End-to-end | One or two main user journeys in a real browser | Playwright |
| Accessibility | WCAG 2.1 AA checks on every screen, a manual keyboard pass, and a unit test that recomputes the token contrast table in `frontend-conventions.md` | `@axe-core/playwright` (D-37) |

The tools are part of the stack in `tech.md`.

## What must be tested

- **Every Confirmed business rule in `product.md`.** In particular: Skip never lowers a score (BR-3); a Guest's Session Preference affects the Group Recommendation, including a Preferred Genre (BR-7); Guests cannot rate (BR-10); other Participants never see a user's Ratings or Taste Profile (BR-18); only Participants can see or act in a Room (BR-19).
- **Session Preference submission (BR-6), Confirmed:**

  | Scenario | Expected |
  | --- | --- |
  | One Inspiration Movie | Valid |
  | Two Inspiration Movies | Valid |
  | Three Inspiration Movies | Invalid |
  | A Preferred Genre, no Inspiration Movies | Valid. Zero Inspiration Movies is not an error when a Preferred Genre is given. |
  | Neither Inspiration Movies nor a Preferred Genre at submission | Invalid |
  | Inspiration Movies and a Preferred Genre together | Invalid (`movie-night-rooms 3.5`) |

- **Ranking determinism and properties:** the same inputs always produce the same order; no Participant's input is ignored (BR-7); a `skip` never changes a score (BR-3); ordering is stable for equal inputs.
- **Negative paths (Confirmed rules):** invalid Room Code, an invalid Session Preference (see the table), malformed input, a non-Participant reading or acting in a Room (BR-19), a Guest trying to rate a Movie (BR-10), a request for another user's Ratings or Taste Profile (BR-18), a full Room and a second Host (BR-13, BR-20), a non-Host starting or closing voting and a duplicate or changed Vote (BR-14, BR-15), a Movie rated `dislike` in Personal Recommendations (BR-17), and a Room used after it is closed or expired (BR-16). Numeric limits (BR-11, BR-12, BR-13, BR-16) are tunable: write tests against the values in the specs and change them only through `docs/DECISIONS.md`.
- **Failure paths:** invalid input, an unauthorized user, an expired or closed Room, and Movie Data Provider timeouts and errors.
- **Boundaries** defined in requirements, such as limits, counts and expiry times.

## Mocking the Movie Data Provider

- **Automated tests never call the real Movie Data Provider.** Real calls make tests slow, flaky, rate-limited and dependent on an API key.
- **A person checks the real provider by hand.** Before each milestone a team member runs the app once with the real Movie Data Provider. Its output is never pasted into Kiro, prompts, issues or the repository (D-30, `movie-data-api.md` rule 12).
- Mock at the Movie Data Provider adapter boundary (see `movie-data-api.md`). Unit and integration tests receive MovieMatch `Movie` objects or recorded sample responses.
- Fixtures are small, hand-made **synthetic** samples in the Movie Data Provider's response shape, with invented titles and IDs, stored under `tests/fixtures/`. Never copy real provider responses, data or images into the repository, because the AI agent reads these files (D-39, `movie-data-api.md` rule 12).
- Test the adapter's own handling of timeouts, HTTP 429, missing fields and malformed responses with mocked HTTP responses.

## Traceability

- Each test references the requirement it verifies (spec folder and criterion), in its name or docstring.
  ```python
  def test_req_3_2_rejects_third_inspiration_movie():
      """movie-night-rooms 3.2"""

  def test_req_3_4_accepts_preferred_genre_without_inspiration_movies():
      """movie-night-rooms 3.4"""
  ```
- Each spec's `tasks.md` lists the tests that a task adds or updates.
- The final submission needs a summary that maps important requirements to their tests. Keep the spec names and criterion numbers consistent so it can be generated easily.

- **Every acceptance criterion in every spec maps to at least one automated test**, named with the spec folder and the criterion number. Specs refer to this rule and do not repeat it.
## Performance reference environment
All performance criteria in the specs are measured in one environment, with the Movie Data Provider mocked: the Docker Compose setup (see `tech.md`) on a machine with 4 CPU cores and 8 GB RAM. Each criterion states its own load (for example [20] concurrent users for 60 seconds), the percentile and the number of runs.
## Reviewing AI-generated tests

- A team member reviews every AI-generated test before merging.
- Assertions must be derived from the requirement. They must not be copied from what the current code happens to return.
- Check that each important test fails when the behavior breaks. For example, temporarily break the rule and confirm the test turns red.
- Reject tests that only check that the code runs, or that mock the very function under test.

## Running and reporting
- **Code changes:** once the relevant implementation and tooling exist, run the code tests, linting and type-checking before each commit: `ruff`, `mypy` and `pytest` (backend), `eslint` and `vitest` (frontend). Tests must pass before a merge to `main`. CI, if added, runs the same commands.
- **Documentation-only changes** (for example during the Steering milestone) do not require running application tests that do not exist yet. They still need human review (see `workflow.md`).
- Tests are deterministic: no wall-clock time or randomness without injection.
- Report real results only. Never claim a test or review that was not run.
- Each side runs with one documented command, which goes in the README once the stack is set up.
- Record the test results for the Beta and Final milestones. Track found defects and their fixes in GitHub Issues (D-51, `workflow.md`).
