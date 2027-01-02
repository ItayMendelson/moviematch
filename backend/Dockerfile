# MovieMatch backend. Python version matches backend/.python-version (3.14).
FROM python:3.14-slim

# uv from its official image, same version the team uses locally.
COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /usr/local/bin/uv

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

WORKDIR /app

# Dependencies first, so code changes do not reinstall them. Runtime only, no dev group.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

COPY app ./app
COPY alembic.ini ./
COPY migrations ./migrations

# Non-root user. /data is the mount point of the SQLite volume and belongs to that user,
# so a fresh named volume takes over this ownership.
RUN groupadd --system app \
    && useradd --system --gid app --no-create-home app \
    && mkdir /data \
    && chown app:app /data
USER app

EXPOSE 8000

# Migrations run first; if they fail, the container stops and the error is in its log (D-64).
# One worker (D-38), so only one process migrates. Proxy headers are trusted from any address
# because the backend port is not published: only nginx on the Compose network can reach it
# (D-63).
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn --factory app.main:create_app --host 0.0.0.0 --port 8000 --workers 1 --proxy-headers --forwarded-allow-ips '*'"]
