"""Test utilities and fixtures."""

import os
import tempfile
from pathlib import Path

import pytest

from config.config_loader import reload_config


@pytest.fixture
def temp_db():
    """Create a temporary SQLite database for testing."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    yield db_path
    
    # Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.fixture
def temp_config_dir():
    """Create a temporary directory for test config."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield temp_dir


@pytest.fixture
def mock_config(temp_db):
    """Create a mock configuration for testing."""
    # This would set up a test config with temp database
    pass
