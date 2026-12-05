---
inclusion: always
---

# Technology

## Decision status

- **Confirmed:** Python for the backend and all recommendation and ranking logic.
- **Proposed (not approved):** React + TypeScript frontend, FastAPI backend, SQLite database, short polling for Room updates.
- **Open:** the external movie data provider (see `movie-data-api.md`), packaging tool, migrations, hosting, MCP server, Skill, linters and test runners.

Treat proposed items as working assumptions. Do not present them as final in specs or documentation. If a task depends on one, say so in the design.

## Proposed stack, explained

The team knows Python well and has limited experience with the other tools. Each proposed tool is free, widely documented and kept to its basic features.

| Technology | What it is | Why it fits MovieMatch |
| --- | --- | --- |
| **Python** (Confirmed) | The backend programming language | The team's strongest language, and well suited to the ranking logic |
| **FastAPI** (Proposed) | A Python library for building web APIs, the URLs the frontend calls to read or change data | Small and Python-only. It checks request data automatically and generates interactive API docs at `/docs`, which helps beginners test endpoints. |
| **Pydantic** (Proposed, comes with FastAPI) | Declares the expected shape of data, such as "a Rating is one of Love/Like/Dislike/Skip" | Rejects invalid input before it reaches our logic |
| **SQLite** (Proposed) | A database stored in a single local file, with no server to install | Zero setup for four developers and for graders. More than enough for a course-sized app. |
| **SQLAlchemy** (Proposed) | A Python library for reading and writing the database through Python classes | Avoids hand-written SQL, prevents SQL injection, and makes a later database change possible |
| **React** (Proposed) | A JavaScript library for building the user interface from reusable components | Suits interactive screens such as swipe cards and live voting. Widely documented. |
| **TypeScript** (Proposed) | JavaScript with type checking | Catches mistakes, such as a misspelled field, before the app runs. Mirrors Pydantic's role on the frontend. |
| **Vite** (Proposed) | The tool that runs the frontend during development and builds it for release | Fast and nearly zero-configuration |
| **Short polling** (Proposed) | The browser asks the backend for the latest Room state every few seconds | Far simpler than real-time push (WebSockets), and a few seconds of delay is acceptable for voting |

Alternatives considered: Django with server-rendered pages (one runtime, but the swipe UI still needs custom JavaScript), and full-stack Next.js (one language, but the ranking would move out of Python). Both remain options until the stack is approved.

## Technical principles

1. **Simplicity first.** Use the smallest solution that meets the spec. Do not add microservices, message queues, caching servers, WebSockets or a cloud database unless a requirement demands it.
2. **Provider-independent core.** Recommendation and ranking code must not import or depend on any specific movie provider. Provider access goes through one adapter (see `movie-data-api.md` and `structure.md`).
3. **Deterministic ranking.** Ranking functions are pure: the same inputs always produce the same output, with no network or database calls inside them. This makes them easy to test and explain.
4. **No ML training.** Use rules, weighted scores and provider data only. This is in the agreed scope.
5. **Server is the authority.** All business rules (rating options, 1–2 Inspiration Movies, voting permissions) are enforced on the backend. The frontend may also check them, but only to give users faster feedback.
6. **Reproducible setup.** A reviewer must be able to install and run the app from the README with no undisclosed manual steps. Required configuration is documented in a `.env.example` file with placeholder values (pending, to be created with the first code).

## Code quality

- Python: follow PEP 8 and add type hints on public functions. Lint and format tool: **Open** (Ruff is the proposed default).
- TypeScript: strict mode, with ESLint and Prettier (proposed).
- Keep functions small, with one responsibility each. Comments explain *why*, not *what*.
- Code, identifiers, comments and commit messages are in English.

## Dependency management

- **Add a dependency only when it removes real work.** Record a one-line justification in the pull request. Prefer the standard library and the framework's built-in features.
- **Pin versions and commit lockfiles,** so every team member and grader installs the same versions. Python packaging tool: **Open** (`uv` or `pip` + `requirements.txt`). Frontend: npm with `package-lock.json` (proposed).
- **Licenses:** permissive licenses (MIT, BSD, Apache-2.0) are fine. Flag copyleft or unclear licenses for team review. The final submission must list dependencies and their licenses.
- Do not add packages that are unmaintained, require paid accounts, or need tools not listed in the README.

## Course tooling requirements

- The course requires at least one purposeful MCP server and one purposeful Skill. Their choices are **Open** and will be documented here once decided.
- Kiro hooks are to be used where they automate a useful check. They are not defined yet.

## Open technical decisions

- Final stack approval.
- Python packaging tool (`uv` vs. `pip`).
- Database migrations (Alembic vs. recreating the database during development).
- Local-only demo vs. a hosted deployment.
- Polling interval (to be set in Design).

## Diagrams

- UML Deployment diagram (browser, backend, database file, external movie provider): **pending**. It will be created as PlantUML source with an image export under `docs/diagrams/`. Add the file reference here once the file exists. It must show the stack and hosting that are actually used.
