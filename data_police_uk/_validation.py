"""Input validation for API parameters."""

from __future__ import annotations

import re
from typing import Sequence

from data_police_uk.exceptions import ValidationError


def validate_latitude(lat: float | int | str) -> float:
    """Validate and return latitude as float."""
    try:
        val = float(lat)
    except (TypeError, ValueError) as e:
        raise ValidationError(f"Invalid latitude: {lat!r}") from e
    if not -90 <= val <= 90:
        raise ValidationError(f"Latitude must be between -90 and 90, got {val}")
    return val


def validate_longitude(lng: float | int | str) -> float:
    """Validate and return longitude as float."""
    try:
        val = float(lng)
    except (TypeError, ValueError) as e:
        raise ValidationError(f"Invalid longitude: {lng!r}") from e
    if not -180 <= val <= 180:
        raise ValidationError(f"Longitude must be between -180 and 180, got {val}")
    return val


def validate_coords(lat: float | int | str, lng: float | int | str) -> tuple[float, float]:
    """Validate and return (lat, lng) tuple."""
    return validate_latitude(lat), validate_longitude(lng)


_DATE_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def validate_date(date: str) -> str:
    """Validate date string in YYYY-MM format."""
    if not isinstance(date, str):
        raise ValidationError(f"Date must be a string in YYYY-MM format, got {type(date).__name__}")
    if not _DATE_PATTERN.match(date):
        raise ValidationError(f"Date must be in YYYY-MM format, got {date!r}")
    return date


def validate_bounding_box(points: Sequence[Sequence[float | int | str]]) -> str:
    """Validate bounding box (list of [lat, lng] pairs) and return as poly param string."""
    if not points or len(points) < 3:
        raise ValidationError("Bounding box must have at least 3 coordinate pairs")
    parts = []
    for pair in points:
        if len(pair) != 2:
            raise ValidationError(f"Each bounding box point must be [lat, lng], got {pair!r}")
        lat, lng = validate_coords(pair[0], pair[1])
        parts.append(f"{lat},{lng}")
    return ":".join(parts)


def validate_force_id(force_id: str) -> str:
    """Validate that force_id is a non-empty lowercase string."""
    if not isinstance(force_id, str) or not force_id.strip():
        raise ValidationError(f"force_id must be a non-empty string, got {force_id!r}")
    return force_id.strip().lower()
