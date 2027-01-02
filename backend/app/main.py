"""FastAPI application factory.

Started with ``uvicorn --factory app.main:create_app``. Settings are read here only until
``core/config`` exists (task 2.1).
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def create_app(frontend_origin: str | None = None) -> FastAPI:
    """Build the app. CORS allows only the configured frontend origin (taste 11.2)."""
    origin = frontend_origin if frontend_origin is not None else os.environ["FRONTEND_ORIGIN"]
    app = FastAPI(
        title="MovieMatch API",
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    return app
