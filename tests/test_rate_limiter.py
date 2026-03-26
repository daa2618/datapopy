"""Tests for rate limiter."""

from __future__ import annotations

import time

import pytest

from data_police_uk._rate_limiter import AsyncRateLimiter, RateLimiter


class TestRateLimiter:
    def test_initial_burst(self):
        """Should allow burst number of immediate acquisitions."""
        rl = RateLimiter(rate=100, burst=3)
        start = time.monotonic()
        for _ in range(3):
            rl.acquire()
        elapsed = time.monotonic() - start
        assert elapsed < 0.1  # All 3 should be near-instant

    def test_rate_limiting_kicks_in(self):
        """After burst is exhausted, acquisition should be delayed."""
        rl = RateLimiter(rate=100, burst=1)
        rl.acquire()  # Use the burst token
        start = time.monotonic()
        rl.acquire()  # This should wait ~10ms
        elapsed = time.monotonic() - start
        assert elapsed >= 0.005  # Some delay expected


@pytest.mark.asyncio
class TestAsyncRateLimiter:
    async def test_initial_burst(self):
        rl = AsyncRateLimiter(rate=100, burst=3)
        start = time.monotonic()
        for _ in range(3):
            await rl.acquire()
        elapsed = time.monotonic() - start
        assert elapsed < 0.1
