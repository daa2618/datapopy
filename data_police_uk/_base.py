"""Shared base logic for sync and async clients — URL building, param construction, namespaces."""

from __future__ import annotations

from typing import Any, Sequence

from data_police_uk._validation import (
    validate_bounding_box,
    validate_coords,
    validate_date,
    validate_force_id,
)


def build_location_params(
    lat: float | str | None = None,
    lng: float | str | None = None,
    date: str | None = None,
    location_id: int | str | None = None,
    bounding_box: Sequence[Sequence[float | int | str]] | None = None,
) -> dict[str, Any]:
    """Build query params dict for location-based API calls."""
    params: dict[str, Any] = {}

    if date is not None:
        params["date"] = validate_date(date)

    if bounding_box is not None:
        params["poly"] = validate_bounding_box(bounding_box)
    elif location_id is not None:
        params["location_id"] = str(location_id)
    elif lat is not None and lng is not None:
        vlat, vlng = validate_coords(lat, lng)
        params["lat"] = str(vlat)
        params["lng"] = str(vlng)

    return params
