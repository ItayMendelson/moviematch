---
inclusion: always
---
# Technology

## Decision status
- **Confirmed:** Python for the backend and all recommendation and ranking logic.
- **Proposed (not approved):** React + TypeScript + Vite frontend, FastAPI backend, Pydantic v2, SQLAlchemy 2.x, SQLite, short polling for Room updates, `uv` for Python packaging, `pytest`, `ruff`.
- **Open:** movie data provider (see `movie-data-api.md`), migrations tool, hosting, MCP server, Skill, CI.

Treat Proposed items as working assumptions. Do not present them as final in specs or documentation. If a task depends on one, say so in the design.

## Proposed stack, explained
The team knows Python well and has limited experience with the other tools. Each tool is free, widely documented and used at its basic level.

| Technology | What it is | Why it fits MovieMatch |
| --- | --- | --- |
| Python (Confirmed) | Backend language | The team's strongest language, well suited to ranking logic |
| FastAPI | Python library for web APIs | Small, validates requests automatically, generates interactive docs at `/docs` |
| Pydantic v2 | Declares the expected shape of data | Rejects invalid input before it reaches our logic |
| SQLite + SQLAlchemy 2.x | Single-file database and a Python access layer | No server to install, no hand-written SQL, PostgreSQL stays a drop-in option |
| React + TypeScript + Vite | UI library, typed JavaScript, dev/build tool | Suits swipe cards and live voting; types catch misspelled fields |
| Short polling | Browser asks for Room state every few seconds | Much simpler than WebSockets; a few seconds of delay is fine for voting |

Alternatives considered: Django with server-rendered pages (one runtime, but the swipe UI still needs custom JavaScript), full-stack Next.js (one language, but ranking would leave Python), WebSockets (lower latency, more complexity). All remain options until the stack is approved.

## Architecture principles
1. **Simplicity first.** Use the smallest solution that meets the spec. No microservices, queues, caching servers, WebSockets or cloud database unless a requirement demands it. A new framework, service or dependency needs a written reason in the relevant design doc.
2. **Layering.** `api -> services -> ranking / models / providers` (see `structure.md`). Routers contain no business logic.
3. **Provider-independent core.** Ranking and services never import provider-specific code. The provider adapter is replaceable by a fake in tests.
4. **Deterministic, explainable ranking.** Ranking functions are pure: same inputs, same output, no network, database, clock or randomness. No ML training.
5. **Server is the authority.** All business rules are enforced on the backend. The frontend may check them only for faster feedback.
6. **Fail visibly.** Provider errors, timeouts and rate limits map to defined API errors, never to silent empty results. Use timeouts and bounded retries on outbound calls.
7. **Stateless API process.** Room state lives in the database, so the API can restart without losing Rooms.
8. **Configuration through environment variables.** `.env.example` is committed with placeholders, `.env` never is.
9. **Reproducible setup.** A reviewer must be able to install and run the app from the README with no undisclosed manual steps.

## Dependency policy
- Add a dependency only when it removes real work. Record a one-line justification in the pull request. Prefer the standard library and built-in framework features.
- Prefer widely used, maintained packages with permissive licenses (MIT, BSD, Apache-2.0). Flag copyleft or unclear licenses for team review. Avoid packages that need paid accounts.
- Pin versions and commit lock files (`uv.lock` or `requirements.txt`, `package-lock.json`).
- List each third-party dependency and its license in `docs/THIRD_PARTY.md`.

## Code quality
- Code, identifiers, comments and commit messages are in English.
- Language-specific rules are in `python-conventions.md` and `frontend-conventions.md`.

## Performance targets (Proposed, refine in requirements)
- Typical API response (excluding provider calls) under 300 ms on a developer laptop.
- Group Recommendation for a full Room computed in under 1 s.
- Room state changes reach other Participants within the polling interval (Open, set in Design; at most 5 s).

## Course tooling
- The course requires at least one purposeful MCP server and one purposeful Skill. Planned choices are in `workflow.md`.
- Hooks are used where they automate a useful check.

## Open technical decisions
Stack approval, `uv` vs `pip`, migrations (Alembic vs recreate in dev), local-only demo vs hosted, polling interval.
