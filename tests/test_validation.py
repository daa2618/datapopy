"""Tests for _validation module."""

from __future__ import annotations

import pytest

from data_police_uk._validation import (
    validate_bounding_box,
    validate_coords,
    validate_date,
    validate_force_id,
    validate_latitude,
    validate_longitude,
)
from data_police_uk.exceptions import ValidationError


class TestValidateLatitude:
    def test_valid_float(self):
        assert validate_latitude(51.5) == 51.5

    def test_valid_string(self):
        assert validate_latitude("51.5") == 51.5

    def test_boundary_values(self):
        assert validate_latitude(-90) == -90.0
        assert validate_latitude(90) == 90.0

    def test_out_of_range(self):
        with pytest.raises(ValidationError, match="between -90 and 90"):
            validate_latitude(91)

    def test_invalid_type(self):
        with pytest.raises(ValidationError, match="Invalid latitude"):
            validate_latitude("abc")


class TestValidateLongitude:
    def test_valid(self):
        assert validate_longitude(-0.1) == -0.1

    def test_boundary_values(self):
        assert validate_longitude(-180) == -180.0
        assert validate_longitude(180) == 180.0

    def test_out_of_range(self):
        with pytest.raises(ValidationError, match="between -180 and 180"):
            validate_longitude(181)


class TestValidateCoords:
    def test_valid(self):
        assert validate_coords(51.5, -0.1) == (51.5, -0.1)

    def test_string_coords(self):
        assert validate_coords("51.5", "-0.1") == (51.5, -0.1)


class TestValidateDate:
    def test_valid(self):
        assert validate_date("2024-01") == "2024-01"
        assert validate_date("2024-12") == "2024-12"

    def test_invalid_format(self):
        with pytest.raises(ValidationError, match="YYYY-MM"):
            validate_date("2024-1")

    def test_invalid_month(self):
        with pytest.raises(ValidationError, match="YYYY-MM"):
            validate_date("2024-13")

    def test_non_string(self):
        with pytest.raises(ValidationError, match="string"):
            validate_date(202401)  # type: ignore[arg-type]


class TestValidateBoundingBox:
    def test_valid_triangle(self):
        result = validate_bounding_box([[51.5, -0.1], [51.6, -0.2], [51.4, -0.3]])
        assert result == "51.5,-0.1:51.6,-0.2:51.4,-0.3"

    def test_too_few_points(self):
        with pytest.raises(ValidationError, match="at least 3"):
            validate_bounding_box([[51.5, -0.1], [51.6, -0.2]])

    def test_invalid_point_length(self):
        with pytest.raises(ValidationError, match="\\[lat, lng\\]"):
            validate_bounding_box([[51.5], [51.6, -0.2], [51.4, -0.3]])


class TestValidateForceId:
    def test_valid(self):
        assert validate_force_id("metropolitan") == "metropolitan"

    def test_strips_and_lowercases(self):
        assert validate_force_id("  Metropolitan  ") == "metropolitan"

    def test_empty(self):
        with pytest.raises(ValidationError, match="non-empty"):
            validate_force_id("")
