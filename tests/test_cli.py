"""Tests for the datapopy CLI."""

from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

from data_police_uk.cli.main import app


FORCES_RESPONSE = [
    {"id": "metropolitan", "name": "Metropolitan Police Service"},
    {"id": "avon-and-somerset", "name": "Avon and Somerset Constabulary"},
]

CRIME_CATEGORIES_RESPONSE = [
    {"url": "all-crime", "name": "All crime"},
    {"url": "shoplifting", "name": "Shoplifting"},
]

CRIMES_RESPONSE = [
    {
        "id": 12345,
        "category": "shoplifting",
        "location_type": "Force",
        "location": {
            "latitude": "51.5",
            "street": {"id": 100, "name": "High Street"},
            "longitude": "-0.1",
        },
        "context": "",
        "outcome_status": None,
        "persistent_id": "abc123",
        "location_subtype": "",
        "month": "2024-01",
    }
]

AVAILABILITY_RESPONSE = [
    {"date": "2024-01", "stop-and-search": ["metropolitan"]},
]

LAST_UPDATED_RESPONSE = {"date": "2024-02-01"}


@pytest.fixture
def runner():
    return CliRunner()


class TestForcesCommands:
    def test_forces_list_json(self, runner, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        result = runner.invoke(app, ["--no-cache", "forces", "list"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert len(data) == 2
        assert data[0]["id"] == "metropolitan"

    def test_forces_list_csv(self, runner, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        result = runner.invoke(app, ["--no-cache", "-o", "csv", "forces", "list"])
        assert result.exit_code == 0
        assert "id,name" in result.output
        assert "metropolitan" in result.output

    def test_forces_list_table(self, runner, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        result = runner.invoke(app, ["--no-cache", "-o", "table", "forces", "list"])
        assert result.exit_code == 0
        assert "metropolitan" in result.output


class TestCrimesCommands:
    def test_crimes_street(self, runner, httpx_mock):
        httpx_mock.add_response(json=CRIMES_RESPONSE)
        result = runner.invoke(app, ["--no-cache", "crimes", "street", "--lat", "51.5", "--lng", "-0.1"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert len(data) == 1

    def test_crimes_categories(self, runner, httpx_mock):
        httpx_mock.add_response(json=CRIME_CATEGORIES_RESPONSE)
        result = runner.invoke(app, ["--no-cache", "crimes", "categories"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert any(c["url"] == "shoplifting" for c in data)

    def test_crimes_last_updated(self, runner, httpx_mock):
        httpx_mock.add_response(json=LAST_UPDATED_RESPONSE)
        result = runner.invoke(app, ["--no-cache", "crimes", "last-updated"])
        assert result.exit_code == 0
        assert "2024-02-01" in result.output


class TestAvailabilityCommand:
    def test_availability(self, runner, httpx_mock):
        httpx_mock.add_response(json=AVAILABILITY_RESPONSE)
        result = runner.invoke(app, ["--no-cache", "availability"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert data[0]["date"] == "2024-01"


class TestCacheCommands:
    def test_cache_clear(self, runner, httpx_mock):
        result = runner.invoke(app, ["cache", "clear"])
        assert result.exit_code == 0
        assert "Cleared" in result.output

    def test_cache_clear_disabled(self, runner, httpx_mock):
        result = runner.invoke(app, ["--no-cache", "cache", "clear"])
        assert result.exit_code == 0
        assert "disabled" in result.output.lower()
