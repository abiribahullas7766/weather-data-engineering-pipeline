import logging
from uuid import uuid4

import pytest

from src import logger as logger_module


@pytest.fixture
def configured_logger(tmp_path, monkeypatch):
    log_file = tmp_path / "weather_pipeline.log"
    monkeypatch.setattr(logger_module, "LOG_FILE", log_file)
    test_logger = logger_module.configure_logger(f"pytest_weather_{uuid4().hex}")

    try:
        yield test_logger, log_file
    finally:
        for handler in list(test_logger.handlers):
            test_logger.removeHandler(handler)
            handler.close()


def test_configure_logger_returns_logger_at_info_level(configured_logger):
    test_logger, _ = configured_logger

    assert isinstance(test_logger, logging.Logger)
    assert test_logger.level == logging.INFO


def test_configure_logger_adds_console_and_file_handlers(configured_logger):
    test_logger, _ = configured_logger

    assert any(
        isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
        for handler in test_logger.handlers
    )
    assert any(
        isinstance(handler, logging.FileHandler)
        for handler in test_logger.handlers
    )


def test_logger_writes_messages_to_temporary_file(configured_logger):
    test_logger, log_file = configured_logger
    message = "temporary logger test message"

    test_logger.info(message)
    for handler in test_logger.handlers:
        handler.flush()

    assert message in log_file.read_text(encoding="utf-8")


def test_configure_logger_does_not_add_duplicate_handlers(configured_logger):
    test_logger, _ = configured_logger
    original_handlers = tuple(test_logger.handlers)

    configured_again = logger_module.configure_logger(test_logger.name)

    assert configured_again is test_logger
    assert tuple(test_logger.handlers) == original_handlers
