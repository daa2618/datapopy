"""HTTP transport layer with retries, timeouts, rate limiting, and caching."""

from __future__ import annotations

import logging
import time
from typing import Any

import httpx

from data_police_uk._rate_limiter import AsyncRateLimiter, RateLimiter
from data_police_uk.cache import Cache
from data_police_uk.exceptions import (
    APIError,
    DatapopyTimeoutError,
    NotFoundError,
    RateLimitError,
)

logger = logging.getLogger("datapopy")

BASE_URL = "https://data.police.uk/api"


def _raise_for_status(response: httpx.Response) -> None:
    """Raise appropriate DatapopyError for non-2xx responses."""
    if response.is_success:
        return
    body = response.text
    url = str(response.url)
    if response.status_code == 404:
        raise NotFoundError(body, url)
    if response.status_code == 429:
        raise RateLimitError(body, url)
    raise APIError(response.status_code, body, url)


class HTTPTransport:
    """Synchronous HTTP transport with retries, rate limiting, and caching."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: float = 30.0,
        retries: int = 3,
        rate_limit: float = 15.0,
        cache: Cache | None = None,
    ) -> None:
        self._base_url = base_url
        self._retries = retries
        self._cache = cache
        self._rate_limiter = RateLimiter(rate=rate_limit)
        self._client = httpx.Client(
            base_url=base_url,
            timeout=httpx.Timeout(timeout),
            headers={"Accept": "application/json"},
        )

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Make a GET request, returning parsed JSON. Uses cache if available."""
        url = path if path.startswith("http") else f"{self._base_url}{path}"

        if self._cache is not None:
            cache_key = Cache.make_key("GET", url, params)
            cached = self._cache.get(cache_key)
            if cached is not None:
                logger.debug("Cache hit: %s", url)
                return cached

        data = self._request_with_retry(url, params)

        if self._cache is not None and data is not None:
            self._cache.set(cache_key, data)

        return data

    def _request_with_retry(self, url: str, params: dict[str, Any] | None) -> Any:
        last_exc: Exception | None = None

        for attempt in range(1, self._retries + 1):
            self._rate_limiter.acquire()
            try:
                response = self._client.get(url, params=params)
                _raise_for_status(response)
                if not response.content:
                    return None
                return response.json()
            except RateLimitError:
                wait = 2 ** attempt
                logger.warning("Rate limited on attempt %d, waiting %ds", attempt, wait)
                time.sleep(wait)
                last_exc = RateLimitError()
            except httpx.TimeoutException as e:
                if attempt == self._retries:
                    raise DatapopyTimeoutError(f"Request timed out after {self._retries} attempts: {url}") from e
                logger.warning("Timeout on attempt %d: %s", attempt, url)
                last_exc = e
            except (NotFoundError, APIError):
                raise
            except httpx.HTTPError as e:
                if attempt == self._retries:
                    raise APIError(0, str(e), url) from e
                logger.warning("HTTP error on attempt %d: %s", attempt, e)
                last_exc = e

        raise last_exc  # type: ignore[misc]

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> HTTPTransport:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class AsyncHTTPTransport:
    """Async HTTP transport with retries, rate limiting, and caching."""

    def __init__(
        self,
        base_url: str = BASE_URL,
        timeout: float = 30.0,
        retries: int = 3,
        rate_limit: float = 15.0,
        cache: Cache | None = None,
    ) -> None:
        self._base_url = base_url
        self._retries = retries
        self._cache = cache
        self._rate_limiter = AsyncRateLimiter(rate=rate_limit)
        self._client = httpx.AsyncClient(
            base_url=base_url,
            timeout=httpx.Timeout(timeout),
            headers={"Accept": "application/json"},
        )

    async def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Make an async GET request, returning parsed JSON."""
        url = path if path.startswith("http") else f"{self._base_url}{path}"

        if self._cache is not None:
            cache_key = Cache.make_key("GET", url, params)
            cached = self._cache.get(cache_key)
            if cached is not None:
                logger.debug("Cache hit: %s", url)
                return cached

        data = await self._request_with_retry(url, params)

        if self._cache is not None and data is not None:
            self._cache.set(cache_key, data)

        return data

    async def _request_with_retry(self, url: str, params: dict[str, Any] | None) -> Any:
        import asyncio

        last_exc: Exception | None = None

        for attempt in range(1, self._retries + 1):
            await self._rate_limiter.acquire()
            try:
                response = await self._client.get(url, params=params)
                _raise_for_status(response)
                if not response.content:
                    return None
                return response.json()
            except RateLimitError:
                wait = 2 ** attempt
                logger.warning("Rate limited on attempt %d, waiting %ds", attempt, wait)
                await asyncio.sleep(wait)
                last_exc = RateLimitError()
            except httpx.TimeoutException as e:
                if attempt == self._retries:
                    raise DatapopyTimeoutError(f"Request timed out after {self._retries} attempts: {url}") from e
                logger.warning("Timeout on attempt %d: %s", attempt, url)
                last_exc = e
            except (NotFoundError, APIError):
                raise
            except httpx.HTTPError as e:
                if attempt == self._retries:
                    raise APIError(0, str(e), url) from e
                logger.warning("HTTP error on attempt %d: %s", attempt, e)
                last_exc = e

        raise last_exc  # type: ignore[misc]

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> AsyncHTTPTransport:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
