---
inclusion: fileMatch
fileMatchPattern: "backend/**/*.py"
---

# Python Backend Conventions

Status: Proposed tooling (`ruff`, `mypy`); the Python language choice is Confirmed.

- Format and lint with `ruff` (format + lint); type-check with `mypy --strict` on `app/`. Code must pass both before commit.
- Type hints on all function signatures. Pydantic models for all API input/output (reject unknown fields); never return ORM objects from routers.
- Business rules live in `services/` and cite the rule ID in a short comment or docstring (e.g. `# BR-6`).
- The ranking function is pure: no I/O, no clock, no randomness (inject any tie-break data).
- Raise domain exceptions in services (`RoomNotFoundError`, `InvalidSessionPreferenceError`); map them to HTTP errors in one central handler. Error bodies use a consistent shape: `{ "error": { "code": "...", "message": "..." } }`.
- Use `async` endpoints and `httpx.AsyncClient` for outbound calls, with explicit timeouts.
- Logging via the standard `logging` module, structured, no personal data or secrets.
- Database schema changes go through the migration approach chosen in `tech.md` (Open: Alembic proposed).
- Functions stay small and single-purpose; avoid comments that restate code, document the "why".
