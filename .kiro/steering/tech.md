---
inclusion: always
---

# Technical Principles and Stack

Status: **proposed**. The only decision the team has made is Python for the backend. Items marked (proposed) need team confirmation. Record changes here, do not contradict them in specs.

## Stack
- Backend: Python 3.12, FastAPI, Pydantic v2 (all request/response models), SQLAlchemy 2.x with Alembic migrations, `httpx` for outbound calls. (proposed: framework and libraries)
- Frontend: React + TypeScript + Vite, mobile-first responsive web app. (proposed)
- Database: SQLite file by default for dev, test, and demo; access only through SQLAlchemy so PostgreSQL stays a drop-in option. (proposed)
- Real-time room updates: FastAPI WebSockets; all other operations are REST/JSON under `/api/v1`. (proposed)
- Movie data: TMDB API v3, accessed only through one backend adapter (`MovieDataProvider` interface). The app must not depend on TMDB types outside that adapter.
- Packaging and run: `uv` for Python dependencies, `npm` for frontend, Docker Compose for one-command local run.

## Architecture principles
1. **Layering**: API routers -> services (business rules) -> repositories (persistence) and provider adapters (external). Routers contain no business logic.
2. **Explainable ranking**: ranking is a pure, deterministic function of its inputs (ratings, session preferences, movie features). It is unit-testable without network or database. No ML training.
3. **External data behind an interface**: the TMDB adapter is replaceable by a fake in tests. No test may call the real TMDB.
4. **Fail visibly**: external-API errors, timeouts and rate limits map to defined API errors, never to silent empty results. Use timeouts and bounded retries on outbound calls.
5. **Stateless API processes**: room state lives in the database, so the API can restart without losing rooms.
6. **Configuration via environment variables**; a `.env.example` is committed, `.env` never is.
7. **Simplicity first**: no new framework, service, or dependency without a written reason in the relevant design doc.

## Dependency policy
- Prefer widely used, actively maintained packages with permissive licenses (MIT, BSD, Apache-2.0).
- Pin versions via lock files (`uv.lock`, `package-lock.json`).
- Record each new third-party dependency and its license in `docs/THIRD_PARTY.md`.
- Do not add a dependency for something achievable in a few lines of standard library code.

## Performance and quality targets (measurable; refine in requirements)
- Typical API response (excluding TMDB calls) under 300 ms on a developer laptop.
- Group Ranking for a full Room (8 participants) computed in under 1 s.
- Room state changes reach other participants within 2 s.
