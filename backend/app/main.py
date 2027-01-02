"""FastAPI application factory.

Started with ``uvicorn --factory app.main:create_app``. Without arguments, settings come from
the environment (`core/config`). Tests pass their own settings, clock and Guest lookup.
"""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.auth import GuestLookup, no_guests
from app.core.clock import Clock, SystemClock
from app.core.config import Settings
from app.core.db import make_engine, make_session_factory
from app.core.errors import install_error_handlers


def create_app(
    settings: Settings | None = None,
    *,
    clock: Clock | None = None,
    guest_lookup: GuestLookup | None = None,
) -> FastAPI:
    settings = settings if settings is not None else Settings.from_env(os.environ)
    engine = make_engine(settings.database_url)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        yield
        engine.dispose()

    app = FastAPI(
        title="MovieMatch API",
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = make_session_factory(engine)
    app.state.clock = clock if clock is not None else SystemClock()
    app.state.guest_lookup = guest_lookup if guest_lookup is not None else no_guests

    install_error_handlers(app)
    # Added last, so it wraps the error middleware and error responses also get CORS headers.
    # CORS allows only the configured frontend origin (taste-profile-and-recommendations 11.2).
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    return app
