"""Logging setup."""

from __future__ import annotations

import logging

import pytest
from flask import Flask

from app.config import Settings
from app.log import configure_logging


@pytest.fixture
def root_logger():
    """Hand the root logger back as it was found."""
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    yield root
    root.handlers[:] = handlers
    root.setLevel(level)


def test_production_logs_to_the_stream_only(root_logger, tmp_path, monkeypatch):
    # The platform collects stdout. A file inside the container is lost on
    # every deploy, and several processes cannot safely rotate one between
    # them.
    monkeypatch.chdir(tmp_path)
    settings = Settings(env="production", secret_key="k" * 32)

    configure_logging(Flask(__name__), settings)

    assert [type(handler) for handler in root_logger.handlers] == [
        logging.StreamHandler
    ]
    assert list(tmp_path.iterdir()) == []
