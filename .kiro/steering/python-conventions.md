---
inclusion: fileMatch
fileMatchPattern: "backend/**/*.py"
---

# Python Backend Conventions

Status: Confirmed (D-1, D-8, D-59).

- Format and lint with `ruff` (format + lint); type-check with `mypy --strict` on `app/`. Code must pass both before commit.
- Type hints on all function signatures. Pydantic models for all API input/output (reject unknown fields); never return ORM objects from routers.
- Business rules live in `services/` and cite the rule ID in a short comment or docstring (e.g. `# BR-6`).
- The ranking function is pure: no I/O, no clock, no randomness (inject any tie-break data).
- Raise domain exceptions in services (`RoomNotFoundError`, `InvalidSessionPreferenceError`); map them to HTTP errors in one central handler. Error bodies use a consistent shape: `{ "error": { "code": "...", "message": "..." } }`.
- Use plain `def` endpoints and dependencies, ordinary SQLAlchemy sessions and `httpx.Client` with explicit timeouts (D-59). FastAPI runs them in a thread pool, so a database or provider call never blocks the event loop. Shared in-memory state, such as rate-limit counters, needs a lock.
- Logging via the standard `logging` module, structured, no personal data or secrets.
- Database schema changes go through Alembic.
- Functions stay small and single-purpose; avoid comments that restate code, document the "why".
