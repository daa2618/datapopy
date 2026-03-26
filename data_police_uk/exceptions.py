"""Datapopy exception hierarchy."""

from __future__ import annotations


class DatapopyError(Exception):
    """Base exception for all datapopy errors."""


class APIError(DatapopyError):
    """Raised when the API returns a non-2xx response."""

    def __init__(self, status_code: int, response_body: str, url: str = "") -> None:
        self.status_code = status_code
        self.response_body = response_body
        self.url = url
        super().__init__(
            f"API request failed ({status_code}): {response_body}"
            + (f" [URL: {url}]" if url else "")
        )


class NotFoundError(APIError):
    """Raised on 404 responses."""

    def __init__(self, response_body: str = "Not found", url: str = "") -> None:
        super().__init__(404, response_body, url)


class RateLimitError(APIError):
    """Raised on 429 responses."""

    def __init__(self, response_body: str = "Rate limited", url: str = "") -> None:
        super().__init__(429, response_body, url)


class ValidationError(DatapopyError):
    """Raised when input validation fails."""


class ForceNotFoundError(ValidationError):
    """Raised when a force ID is not recognized."""

    def __init__(self, force_id: str) -> None:
        self.force_id = force_id
        super().__init__(f"Force not found: {force_id!r}")


class NeighbourhoodNotFoundError(ValidationError):
    """Raised when a neighbourhood ID is not recognized."""

    def __init__(self, neighbourhood_id: str, force_id: str = "") -> None:
        self.neighbourhood_id = neighbourhood_id
        self.force_id = force_id
        msg = f"Neighbourhood not found: {neighbourhood_id!r}"
        if force_id:
            msg += f" (force: {force_id!r})"
        super().__init__(msg)


class CacheError(DatapopyError):
    """Raised when cache operations fail."""


class DatapopyTimeoutError(DatapopyError):
    """Raised when a request times out."""
