"""Pytest configuration — use a temp DB for tests."""

import os
import tempfile
import pytest


@pytest.fixture(autouse=True)
def _use_temp_db(tmp_path, monkeypatch):
    """Point the storage module at a temporary database for each test."""
    db_file = str(tmp_path / "test_phishing.db")
    monkeypatch.setenv("DB_PATH", db_file)
    # Re-init the DB module so it picks up the new path
    import app.storage as storage
    storage.DB_PATH = db_file
    storage.init_db()
