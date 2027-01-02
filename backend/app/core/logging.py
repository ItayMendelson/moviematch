"""Logging for the app's own loggers (`python-conventions.md`, Logging; D-68).

uvicorn configures only its own loggers. Without this, messages from `app.*` at INFO, such as
the cleanup loop's counts, would be dropped, and warnings would print without a level or name.
The `app` logger gets one stream handler at INFO. It still propagates, so test log capture sees
every message. No message may contain personal data, tokens or secrets (`security-privacy.md`).
"""

import logging
import sys

APP_LOGGER = "app"
_FORMAT = "%(levelname)s [%(name)s] %(message)s"


def configure_app_logging() -> None:
    """Idempotent: a second call, for example from a second `create_app`, adds nothing."""
    logger = logging.getLogger(APP_LOGGER)
    if any(getattr(handler, "_mm_app_handler", False) for handler in logger.handlers):
        return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(_FORMAT))
    handler._mm_app_handler = True  # type: ignore[attr-defined]
    logger.addHandler(handler)
    if logger.level == logging.NOTSET:
        logger.setLevel(logging.INFO)
