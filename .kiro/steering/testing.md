---
inclusion: fileMatch
fileMatchPattern: "**/tests/**"
---

# Testing Standards

- Backend: `pytest`. Frontend: `Vitest` for units/components, `Playwright` for a small end-to-end suite of the principal journeys.
- Layers: unit tests (ranking, rules, validators), integration tests (API + test database + fake TMDB provider), and end-to-end tests for the two main journeys.
- Every acceptance criterion in a spec maps to at least one test; name tests or tag them with the requirement ID (e.g. `# R4.2`). Keep a traceability summary in `docs/TRACEABILITY.md`.
- Cover negative paths: invalid Room Code, full Room, invalid Session Preferences (more than 2 Movie Picks, empty submission, same genre suggested and excluded, BR-4), exclusions that leave too few candidates (BR-12), non-Host closing voting, duplicate votes, TMDB timeout/429/5xx, malformed input.
- Never call the real TMDB in tests; use the `MovieDataProvider` fake with fixed data.
- Tests must be deterministic: no reliance on wall-clock time or randomness without injection.
- Review AI-generated tests: assertions must check behavior against the requirement, not mirror the implementation. A test that cannot fail does not count.
- Property-style tests for ranking where useful (e.g. no participant's input is ignored; no movie of an excluded genre appears in the Group Ranking, BR-11; result order is stable for equal inputs).
- Run before every commit: ruff, mypy, pytest (backend); eslint, vitest (frontend). CI should run the same commands.
- Report real results only. Record known failures and defects in the issue tracker.
