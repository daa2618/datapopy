"""Tests for AsyncPoliceClient."""

from __future__ import annotations

import pytest

from data_police_uk.async_client import AsyncPoliceClient


FORCES_RESPONSE = [
    {"id": "metropolitan", "name": "Metropolitan Police Service"},
    {"id": "avon-and-somerset", "name": "Avon and Somerset Constabulary"},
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


@pytest.fixture
def async_client(tmp_path):
    return AsyncPoliceClient(cache=False)


@pytest.mark.asyncio
class TestAsyncForces:
    async def test_list(self, async_client, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        forces = await async_client.forces.list()
        assert len(forces) == 2
        assert forces[0].id == "metropolitan"
        await async_client.close()

    async def test_search(self, async_client, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        results = await async_client.forces.search("metropolitan")
        assert len(results) == 1
        await async_client.close()


@pytest.mark.asyncio
class TestAsyncCrimes:
    async def test_street_level(self, async_client, httpx_mock):
        httpx_mock.add_response(json=CRIMES_RESPONSE)
        crimes = await async_client.crimes.street_level(lat=51.5, lng=-0.1, date="2024-01")
        assert len(crimes) == 1
        assert crimes[0].category == "shoplifting"
        await async_client.close()
