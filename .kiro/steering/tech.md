---
inclusion: always
---
# Technology

## Decision status
- **Confirmed:** Python for the backend and all recommendation and ranking logic. Docker for running the application.
- **Proposed (not approved):** React + TypeScript + Vite frontend, FastAPI backend, Pydantic v2, SQLAlchemy 2.x, SQLite, short polling for Room updates, Docker Compose and the container layout below, `uv` for Python packaging, Alembic for database migrations, `httpx` for outbound calls, `pytest`, `ruff` and `mypy` for the backend, ESLint, Prettier, Vitest with Testing Library and Playwright for the frontend.
- **Open:** see "Open technical decisions" at the end of this file. It is the only list of open technical decisions.

Treat Proposed items as working assumptions. Do not present them as final in specs or documentation. If a task depends on one, say so in the design.

## Proposed stack, explained
The team knows Python well and has limited experience with the other tools. Each tool is free, widely documented and used at its basic level.

| Technology | What it is | Why it fits MovieMatch |
| --- | --- | --- |
| Python (Confirmed) | Backend language | The team's strongest language, well suited to ranking logic |
| Docker (Confirmed) | Packages each part of the app with its exact runtime and libraries into a container that runs the same way on any machine | All four team members and graders run identical environments, so there's no "works on my machine". Setup becomes one documented command instead of installing Python, Node and libraries by hand. |
| Docker Compose | A single file that describes and starts several containers together | Starts the frontend and backend containers with one command |
| FastAPI | Python library for web APIs | Small, validates requests automatically, generates interactive docs at `/docs` |
| Pydantic v2 | Declares the expected shape of data | Rejects invalid input before it reaches our logic |
| SQLite + SQLAlchemy 2.x | Single-file database and a Python access layer | No database server to run, no hand-written SQL. Moving to another database later (for example PostgreSQL) is possible but would need adjustments to configuration, migrations and possibly queries. |
| React + TypeScript + Vite | UI library, typed JavaScript, dev/build tool | Suits swipe cards and live voting; types catch misspelled fields |
| Short polling | Browser asks for Room state every few seconds | Much simpler than WebSockets; a few seconds of delay is fine for voting |

## Container and deployment architecture
Docker is Confirmed. Everything else in this section is Proposed. The diagram is the [UML Deployment diagram](../../docs/diagrams/deployment.png).
- **Frontend container:** serves the built web UI to the browser.
- **Backend container:** runs the Python application. It is the only component that calls the Movie Data Provider.
- **Docker Compose:** coordinates the two containers on one application host, either a developer machine or a single hosted server. The hosting location is Open.
- **Persistent Docker volume:** holds the SQLite database file (if SQLite is approved), so data survives container restarts and rebuilds.
- **Credentials:** the Movie Data Provider's API keys and secrets are passed to the backend container at runtime from `.env`. They are never built into an image, never sent to the frontend, and never committed (see `security-privacy.md`).
- No Kubernetes, no microservices and no extra infrastructure containers unless a requirement demands them.
- Docker configuration files (`Dockerfile`, compose file) are not created yet. They are added with the first implementation task.

Alternatives considered: Django with server-rendered pages (one runtime, but the swipe UI still needs custom JavaScript), full-stack Next.js (one language, but ranking would leave Python), WebSockets (lower latency, more complexity). All remain options until the stack is approved.

## Architecture principles
1. **Simplicity first.** Use the smallest solution that meets the spec. No microservices, queues, caching servers, WebSockets or cloud database unless a requirement demands it. A new framework, service or dependency needs a written reason in the relevant design doc.
2. **Layering.** `api -> services -> ranking / models / providers` (see `structure.md`; `providers/` holds the Movie Data Provider adapter). Routers contain no business logic.
3. **Movie Data Provider-independent core.** Ranking and services never import Movie Data Provider-specific code. The Movie Data Provider adapter is replaceable by a fake in tests.
4. **Deterministic, explainable ranking.** Ranking functions are pure: same inputs, same output, no network, database, clock or randomness. No ML training.
5. **Server is the authority.** All business rules are enforced on the backend. The frontend may check them only for faster feedback.
6. **Fail visibly.** Movie Data Provider errors, timeouts and rate limits map to defined API errors, never to silent empty results. Use timeouts and bounded retries on outbound calls.
7. **Stateless API process.** Room state lives in the database, so the API can restart without losing Rooms.
8. **Configuration through environment variables.** `.env.example` is committed with placeholders, `.env` never is.
9. **Reproducible setup.** A reviewer must be able to install and run the app from the README with no undisclosed manual steps. The intended path is Docker. Docker Compose is the proposed way to start everything.

## Dependency policy
- Add a dependency only when it removes real work. Record a one-line justification in the pull request. Prefer the standard library and built-in framework features.
- Prefer widely used, maintained packages with permissive licenses (MIT, BSD, Apache-2.0). Flag copyleft or unclear licenses for team review. Avoid packages that need paid accounts.
- Pin versions and commit lock files (`uv.lock` or `requirements.txt`, `package-lock.json`).
- List each third-party dependency and its license in `docs/THIRD_PARTY.md`.

## Code quality
- Code, identifiers, comments and commit messages are in English.
- Language-specific rules are in `python-conventions.md` and `frontend-conventions.md`.

## Performance targets (Proposed, refine in requirements)
- Typical API response (excluding Movie Data Provider calls) under 300 ms on a developer laptop.
- Group Recommendation for a full Room computed in under 1 s.
- Room state changes reach other Participants within [5 s]. The short polling interval is chosen in Design so that this target holds.

## Course tooling
- The course requires at least one purposeful MCP server and one purposeful Skill. Planned choices are in `workflow.md`.
- Hooks are used where they automate a useful check.

## Open technical decisions
This is the only list of open technical decisions. Open product decisions are listed only in `product.md`. Items marked Proposed above are not Open: they wait for team approval.
- Movie Data Provider: which one, and the documented check of its terms (see `movie-data-api.md`).
- Which Movie Data Provider endpoints supply Onboarding candidates and recommendations (decided in Design).
- Cache duration for movie metadata, within the Movie Data Provider's terms.
- Hosting: a local-only demo or a hosted server, and where.
- The exact container configuration (Dockerfiles and compose file), created with the first implementation task.
- MCP server and Skill (planned choices are in `workflow.md`).
- CI.
- Project license.
- Collaboration tools: task tracker and team chat (see `workflow.md`).
- Redistribution permission for `docs/course-requirements.md` (instructor confirmation needed).
