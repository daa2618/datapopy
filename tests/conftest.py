"""Shared test fixtures."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from data_police_uk.cache import Cache


@pytest.fixture
def tmp_cache(tmp_path: Path) -> Cache:
    """Provide a Cache backed by a temporary SQLite database."""
    return Cache(path=tmp_path / "test_cache.db", default_ttl=60)
