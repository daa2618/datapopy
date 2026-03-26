"""Tests for the SQLite cache."""

from __future__ import annotations

import time

import pytest

from data_police_uk.cache import Cache


class TestCacheKey:
    def test_deterministic(self):
        k1 = Cache.make_key("GET", "/forces", {"a": 1})
        k2 = Cache.make_key("GET", "/forces", {"a": 1})
        assert k1 == k2

    def test_different_params(self):
        k1 = Cache.make_key("GET", "/forces", {"a": 1})
        k2 = Cache.make_key("GET", "/forces", {"a": 2})
        assert k1 != k2

    def test_param_order_irrelevant(self):
        k1 = Cache.make_key("GET", "/forces", {"a": 1, "b": 2})
        k2 = Cache.make_key("GET", "/forces", {"b": 2, "a": 1})
        assert k1 == k2


class TestCacheOperations:
    def test_set_and_get(self, tmp_cache: Cache):
        tmp_cache.set("k1", {"hello": "world"})
        assert tmp_cache.get("k1") == {"hello": "world"}

    def test_get_missing(self, tmp_cache: Cache):
        assert tmp_cache.get("nonexistent") is None

    def test_ttl_expiry(self, tmp_cache: Cache):
        tmp_cache.set("k1", "value", ttl=0)
        time.sleep(0.05)
        assert tmp_cache.get("k1") is None

    def test_delete(self, tmp_cache: Cache):
        tmp_cache.set("k1", "value")
        tmp_cache.delete("k1")
        assert tmp_cache.get("k1") is None

    def test_clear_all(self, tmp_cache: Cache):
        tmp_cache.set("k1", "a")
        tmp_cache.set("k2", "b")
        count = tmp_cache.clear()
        assert count == 2
        assert tmp_cache.get("k1") is None

    def test_clear_older_than(self, tmp_cache: Cache):
        tmp_cache.set("old", "a", ttl=9999)
        time.sleep(0.1)
        tmp_cache.set("new", "b", ttl=9999)
        tmp_cache.clear(older_than=0.05)
        assert tmp_cache.get("old") is None
        assert tmp_cache.get("new") == "b"

    def test_overwrite(self, tmp_cache: Cache):
        tmp_cache.set("k1", "old")
        tmp_cache.set("k1", "new")
        assert tmp_cache.get("k1") == "new"
