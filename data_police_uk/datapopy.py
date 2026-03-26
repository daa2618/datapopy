"""Backward-compatible v1 API surface.

All classes here are thin wrappers around the v2 PoliceClient.
They are deprecated and will be removed in v3.

For new code, use::

    from data_police_uk import PoliceClient
    client = PoliceClient()
"""

from data_police_uk._compat import (  # noqa: F401
    CrimesData,
    DataForForce,
    DataPoliceUK,
    NeighborhoodNotFound,
    Neighborhoods,
    StopAndSearches,
)

__all__ = [
    "DataPoliceUK",
    "DataForForce",
    "CrimesData",
    "Neighborhoods",
    "StopAndSearches",
    "NeighborhoodNotFound",
]
