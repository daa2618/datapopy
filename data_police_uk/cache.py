"""SQLite-backed disk cache with TTL."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import zlib
from pathlib import Path
from typing import Any

from data_police_uk.exceptions import CacheError

_DEFAULT_PATH = Path.home() / ".datapopy" / "cache.db"
_DEFAULT_TTL = 86400  # 24 hours


class Cache:
    """Thread-safe SQLite cache with TTL and zlib compression."""

    def __init__(
        self,
        path: str | Path = _DEFAULT_PATH,
        default_ttl: int = _DEFAULT_TTL,
    ) -> None:
        self._path = Path(path)
        self._default_ttl = default_ttl
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self._path), check_same_thread=False)

    def _init_db(self) -> None:
        try:
            with self._connect() as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS cache ("
                    "  key TEXT PRIMARY KEY,"
                    "  value BLOB NOT NULL,"
                    "  created_at REAL NOT NULL,"
                    "  ttl INTEGER NOT NULL"
                    ")"
                )
        except sqlite3.Error as e:
            raise CacheError(f"Failed to initialize cache: {e}") from e

    @staticmethod
    def make_key(method: str, url: str, params: dict[str, Any] | None = None) -> str:
        """Create a deterministic cache key from request parameters."""
        parts = f"{method}:{url}"
        if params:
            sorted_params = json.dumps(params, sort_keys=True)
            parts += f":{sorted_params}"
        return hashlib.sha256(parts.encode()).hexdigest()

    def get(self, key: str) -> Any | None:
        """Get a cached value, returning None if missing or expired."""
        try:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT value, created_at, ttl FROM cache WHERE key = ?",
                    (key,),
                ).fetchone()
        except sqlite3.Error as e:
            raise CacheError(f"Cache read failed: {e}") from e

        if row is None:
            return None

        value_blob, created_at, ttl = row
        if time.time() - created_at > ttl:
            self.delete(key)
            return None

        return json.loads(zlib.decompress(value_blob))

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Store a value in the cache."""
        ttl = ttl if ttl is not None else self._default_ttl
        blob = zlib.compress(json.dumps(value).encode())
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO cache (key, value, created_at, ttl) VALUES (?, ?, ?, ?)",
                    (key, blob, time.time(), ttl),
                )
        except sqlite3.Error as e:
            raise CacheError(f"Cache write failed: {e}") from e

    def delete(self, key: str) -> None:
        """Delete a specific cache entry."""
        try:
            with self._connect() as conn:
                conn.execute("DELETE FROM cache WHERE key = ?", (key,))
        except sqlite3.Error as e:
            raise CacheError(f"Cache delete failed: {e}") from e

    def clear(self, older_than: float | None = None) -> int:
        """Clear cache entries. If older_than (seconds) is given, only clear entries older than that."""
        try:
            with self._connect() as conn:
                if older_than is not None:
                    cutoff = time.time() - older_than
                    cursor = conn.execute("DELETE FROM cache WHERE created_at < ?", (cutoff,))
                else:
                    cursor = conn.execute("DELETE FROM cache")
                return cursor.rowcount
        except sqlite3.Error as e:
            raise CacheError(f"Cache clear failed: {e}") from e
