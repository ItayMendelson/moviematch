"""Alembic environment. Uses the application's engine setup, so migrations get the same
SQLite pragmas and transaction handling as the app (app/core/db.py)."""

import os
from logging.config import fileConfig

from alembic import context

from app.core.config import database_url_from_env
from app.core.db import make_engine
from app.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def _database_url() -> str:
    # Tests set the URL on the Config; the container and developers use DATABASE_URL.
    return config.get_main_option("sqlalchemy.url") or database_url_from_env(os.environ)


def run_migrations_offline() -> None:
    context.configure(
        url=_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = make_engine(_database_url())
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                render_as_batch=True,
                # SQLite supports transactional DDL: a failing migration leaves no partial schema.
                transactional_ddl=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
