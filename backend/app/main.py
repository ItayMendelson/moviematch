"""FastAPI application factory.

Started with ``uvicorn --factory app.main:create_app``. Without arguments, settings come from
the environment (`core/config`). Tests pass their own settings, clock and Guest lookup.
"""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.expired_rooms import install_expired_room_handler
from app.api.me import router as me_router
from app.api.movies import router as movies_router
from app.api.provider_errors import install_provider_error_handler
from app.api.rooms import router as rooms_router
from app.core.auth import GuestLookup, lookup_guest_participations
from app.core.clock import Clock, SystemClock
from app.core.config import Settings
from app.core.db import make_engine, make_session_factory
from app.core.errors import install_error_handlers
from app.core.logging import configure_app_logging
from app.core.rate_limit import SlidingWindowLimiter
from app.providers.base import MovieDataProvider
from app.providers.factory import provider_from_settings
from app.providers.tmdb import TmdbProvider
from app.services.activity_tracker import ActivityTracker
from app.services.auth_service import AuthService, sign_in_limiter
from app.services.cleanup import CleanupLoop, default_cleanup_steps
from app.services.guest_identity import GuestIdentityService
from app.services.movie_catalog import MovieCatalog
from app.services.passwords import PasswordHashing
from app.services.privacy_notice_service import PrivacyNoticeService
from app.services.room_codes import RoomCodeGenerator
from app.services.room_expiry import RoomExpiry
from app.services.room_guard import RoomGuard
from app.services.room_service import RoomService, join_limiter


def create_app(
    settings: Settings | None = None,
    *,
    clock: Clock | None = None,
    guest_lookup: GuestLookup | None = None,
    provider: MovieDataProvider | None = None,
    password_hashing: PasswordHashing | None = None,
    sign_in_rate_limiter: SlidingWindowLimiter | None = None,
    join_rate_limiter: SlidingWindowLimiter | None = None,
    cleanup_loop: CleanupLoop | None = None,
) -> FastAPI:
    configure_app_logging()
    settings = settings if settings is not None else Settings.from_env(os.environ)
    engine = make_engine(settings.database_url)
    # An injected provider (tests, FakeProvider) belongs to the caller. Otherwise the settings
    # decide, and building it makes no request (D-72).
    owned_provider = provider is None
    provider = provider if provider is not None else provider_from_settings(settings)

    @asynccontextmanager
    async def lifespan(running_app: FastAPI) -> AsyncIterator[None]:
        loop: CleanupLoop = running_app.state.cleanup_loop
        loop.start()  # runs once at once, then every [10] minutes (D-36, D-68)
        try:
            yield
        finally:
            # The thread uses the engine, so it stops first. stop() ends the wait between runs
            # at once and waits only for a step that is running.
            loop.stop()
            if owned_provider and isinstance(provider, TmdbProvider):
                provider.close()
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
    app.state.guest_lookup = guest_lookup or lookup_guest_participations
    app.state.catalog = MovieCatalog(app.state.session_factory, provider, app.state.clock)
    # Tests inject a fast hasher and a limiter with a fake clock; production uses the defaults.
    app.state.sign_in_limiter = (
        sign_in_rate_limiter if sign_in_rate_limiter is not None else sign_in_limiter()
    )
    app.state.auth_service = AuthService(
        app.state.session_factory,
        password_hashing if password_hashing is not None else PasswordHashing(),
        app.state.sign_in_limiter,
        app.state.clock,
        settings.session_days,
    )
    app.state.privacy_notice_service = PrivacyNoticeService(
        app.state.session_factory, app.state.clock
    )

    app.state.join_limiter = join_rate_limiter if join_rate_limiter is not None else join_limiter()
    app.state.room_expiry = RoomExpiry(app.state.session_factory, app.state.clock)
    # Started and stopped by the lifespan. Tests inject their own loop, and a plain TestClient
    # without `with` does not run the lifespan, so it starts no thread.
    app.state.cleanup_loop = (
        cleanup_loop
        if cleanup_loop is not None
        else CleanupLoop(default_cleanup_steps(app.state.room_expiry, app.state.catalog))
    )
    app.state.room_service = RoomService(
        app.state.session_factory,
        RoomGuard(app.state.clock),
        ActivityTracker(app.state.clock),
        RoomCodeGenerator(),
        GuestIdentityService(),
        app.state.clock,
    )
    install_error_handlers(app)
    install_provider_error_handler(app)
    install_expired_room_handler(app)
    app.include_router(auth_router)
    app.include_router(me_router)
    app.include_router(movies_router)
    app.include_router(rooms_router)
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
