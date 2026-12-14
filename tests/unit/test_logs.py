import io
import json
import logging
from datetime import date

import pytest

from customer_data_pipeline.common.logs import LOGGER_NAME, configure_logging


@pytest.fixture(autouse=True)
def restore_logger():
    logger = logging.getLogger(LOGGER_NAME)
    saved = logger.handlers, logger.level, logger.propagate
    yield
    logger.handlers, logger.level, logger.propagate = saved


def test_writes_one_json_object_with_nested_fields():
    stream = io.StringIO()
    logger = configure_logging(stream=stream)

    logger.info("read %s", "file", extra={"fields": {"rows": 3, "day": date(2026, 1, 5)}})

    entry = json.loads(stream.getvalue())
    assert entry["level"] == "INFO"
    assert entry["message"] == "read file"
    assert entry["fields"] == {"rows": 3, "day": "2026-01-05"}
    assert entry["timestamp"].endswith("+00:00")


def test_includes_the_failure_reason():
    stream = io.StringIO()
    logger = configure_logging(stream=stream)

    try:
        raise RuntimeError("boom")
    except RuntimeError:
        logger.exception("failed")

    assert "RuntimeError: boom" in json.loads(stream.getvalue())["exception"]


def test_repeated_configuration_does_not_duplicate_output():
    stream = io.StringIO()
    configure_logging(stream=stream)
    configure_logging(stream=stream).info("once")

    assert len(stream.getvalue().splitlines()) == 1
