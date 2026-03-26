"""datapopy — A Python wrapper for the data.police.uk API."""

from data_police_uk.async_client import AsyncPoliceClient
from data_police_uk.client import PoliceClient
from data_police_uk.exceptions import (
    APIError,
    CacheError,
    DatapopyError,
    DatapopyTimeoutError,
    ForceNotFoundError,
    NeighbourhoodNotFoundError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)

__version__ = "2.0.0"

__all__ = [
    "AsyncPoliceClient",
    "PoliceClient",
    "DatapopyError",
    "APIError",
    "NotFoundError",
    "RateLimitError",
    "ValidationError",
    "ForceNotFoundError",
    "NeighbourhoodNotFoundError",
    "CacheError",
    "DatapopyTimeoutError",
]
