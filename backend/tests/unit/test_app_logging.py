"""`core/logging`: the app's INFO messages reach a handler, and setting it up twice adds one."""

import io
import logging

from app.core.logging import APP_LOGGER, configure_app_logging


def _app_handlers() -> list[logging.Handler]:
    return [
        h for h in logging.getLogger(APP_LOGGER).handlers if getattr(h, "_mm_app_handler", False)
    ]


def test_setting_up_twice_adds_one_handler_at_info() -> None:
    configure_app_logging()
    configure_app_logging()
    assert len(_app_handlers()) == 1
    assert logging.getLogger(APP_LOGGER).getEffectiveLevel() <= logging.INFO


def test_an_info_message_of_the_cleanup_loop_reaches_the_handler() -> None:
    """The counts of the first cleanup run must reach the container log (D-68 (7))."""
    configure_app_logging()
    (handler,) = _app_handlers()
    assert isinstance(handler, logging.StreamHandler)
    buffer = io.StringIO()
    original = handler.setStream(buffer)
    try:
        logging.getLogger("app.services.cleanup").info("Cleanup step %s: %s", "rooms", "deleted=0")
    finally:
        handler.setStream(original)
    assert buffer.getvalue() == "INFO [app.services.cleanup] Cleanup step rooms: deleted=0\n"
