"""Integration tests for PoliceClient using mocked HTTP responses."""

from __future__ import annotations

import pytest

from data_police_uk.client import PoliceClient


FORCES_RESPONSE = [
    {"id": "metropolitan", "name": "Metropolitan Police Service"},
    {"id": "avon-and-somerset", "name": "Avon and Somerset Constabulary"},
]

FORCE_DETAIL_RESPONSE = {
    "id": "metropolitan",
    "name": "Metropolitan Police Service",
    "description": None,
    "url": "https://www.met.police.uk/",
    "telephone": "101",
    "engagement_methods": [],
}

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

NEIGHBOURHOODS_RESPONSE = [
    {"id": "E05009317", "name": "Bethnal Green East"},
    {"id": "E05009318", "name": "Blackwall and Cubitt Town"},
]

NEIGHBOURHOOD_DETAIL_RESPONSE = {
    "id": "E05009317",
    "name": "Bethnal Green East",
    "url_force": "https://www.met.police.uk/area",
    "centre": {"latitude": "51.5267", "longitude": "-0.0467528"},
    "population": "0",
    "contact_details": {},
    "links": [],
    "locations": [],
}

BOUNDARY_RESPONSE = [
    {"latitude": "51.5", "longitude": "-0.1"},
    {"latitude": "51.6", "longitude": "-0.2"},
    {"latitude": "51.4", "longitude": "-0.3"},
]

STOP_SEARCH_RESPONSE = [
    {
        "type": "Person search",
        "datetime": "2024-01-01T01:47:58+00:00",
        "age_range": "18-24",
        "gender": "Male",
        "self_defined_ethnicity": None,
        "officer_defined_ethnicity": "White",
        "legislation": "PACE 1984",
        "object_of_search": "Stolen goods",
        "outcome": "No further action",
        "outcome_object": None,
        "outcome_linked_to_object_of_search": False,
        "removal_of_more_than_outer_clothing": False,
        "involved_person": True,
        "operation": None,
        "operation_name": None,
        "location": {
            "latitude": "51.5",
            "street": {"id": 100, "name": "High Street"},
            "longitude": "-0.1",
        },
    }
]

AVAILABILITY_RESPONSE = [
    {"date": "2024-01", "stop-and-search": ["metropolitan"]},
]

LAST_UPDATED_RESPONSE = {"date": "2024-02-01"}


@pytest.fixture
def client(httpx_mock, tmp_path):
    """PoliceClient with cache in tmp directory."""
    c = PoliceClient(cache=True, cache_path=tmp_path / "cache.db", cache_ttl=60)
    yield c
    c.close()


class TestForces:
    def test_list(self, client, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        forces = client.forces.list()
        assert len(forces) == 2
        assert forces[0].id == "metropolitan"

    def test_get(self, client, httpx_mock):
        httpx_mock.add_response(json=FORCE_DETAIL_RESPONSE)
        detail = client.forces.get("metropolitan")
        assert detail.telephone == "101"

    def test_senior_officers_empty(self, client, httpx_mock):
        httpx_mock.add_response(json=[])
        officers = client.forces.senior_officers("metropolitan")
        assert officers == []

    def test_search(self, client, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        results = client.forces.search("metropolitan")
        assert len(results) == 1
        assert results[0].id == "metropolitan"


class TestCrimes:
    def test_categories(self, client, httpx_mock):
        httpx_mock.add_response(json=CRIME_CATEGORIES_RESPONSE)
        cats = client.crimes.categories()
        assert len(cats) == 2
        assert cats[1].url == "shoplifting"

    def test_street_level(self, client, httpx_mock):
        httpx_mock.add_response(json=CRIMES_RESPONSE)
        crimes = client.crimes.street_level(lat=51.5, lng=-0.1, date="2024-01")
        assert len(crimes) == 1
        assert crimes[0].category == "shoplifting"
        assert crimes[0].location.street.name == "High Street"

    def test_street_level_with_category(self, client, httpx_mock):
        httpx_mock.add_response(json=CRIMES_RESPONSE)
        crimes = client.crimes.street_level("shoplifting", lat=51.5, lng=-0.1)
        assert len(crimes) == 1

    def test_outcomes(self, client, httpx_mock):
        httpx_mock.add_response(json=[{
            "category": {"code": "no-further-action", "name": "No further action"},
            "date": "2024-01",
            "person_id": None,
            "crime": CRIMES_RESPONSE[0],
        }])
        outcomes = client.crimes.outcomes(lat=51.5, lng=-0.1)
        assert len(outcomes) == 1
        assert outcomes[0].category.code == "no-further-action"

    def test_last_updated(self, client, httpx_mock):
        httpx_mock.add_response(json=LAST_UPDATED_RESPONSE)
        date = client.crimes.last_updated()
        assert date == "2024-02-01"

    def test_search_categories(self, client, httpx_mock):
        httpx_mock.add_response(json=CRIME_CATEGORIES_RESPONSE)
        results = client.crimes.search_categories("shop")
        assert any(c.url == "shoplifting" for c in results)


class TestNeighbourhoods:
    def test_list(self, client, httpx_mock):
        httpx_mock.add_response(json=NEIGHBOURHOODS_RESPONSE)
        hoods = client.neighbourhoods.list("metropolitan")
        assert len(hoods) == 2

    def test_get(self, client, httpx_mock):
        httpx_mock.add_response(json=NEIGHBOURHOOD_DETAIL_RESPONSE)
        detail = client.neighbourhoods.get("metropolitan", "E05009317")
        assert detail.name == "Bethnal Green East"

    def test_boundary(self, client, httpx_mock):
        httpx_mock.add_response(json=BOUNDARY_RESPONSE)
        points = client.neighbourhoods.boundary("metropolitan", "E05009317")
        assert len(points) == 3

    def test_search(self, client, httpx_mock):
        httpx_mock.add_response(json=NEIGHBOURHOODS_RESPONSE)
        results = client.neighbourhoods.search("metropolitan", "Bethnal")
        assert len(results) >= 1


class TestStopSearch:
    def test_by_area(self, client, httpx_mock):
        httpx_mock.add_response(json=STOP_SEARCH_RESPONSE)
        results = client.stop_search.by_area(lat=51.5, lng=-0.1, date="2024-01")
        assert len(results) == 1
        assert results[0].type == "Person search"

    def test_by_force(self, client, httpx_mock):
        httpx_mock.add_response(json=STOP_SEARCH_RESPONSE)
        results = client.stop_search.by_force("metropolitan", date="2024-01")
        assert len(results) == 1

    def test_no_location(self, client, httpx_mock):
        httpx_mock.add_response(json=[])
        results = client.stop_search.no_location("metropolitan")
        assert results == []


class TestAvailability:
    def test_availability(self, client, httpx_mock):
        httpx_mock.add_response(json=AVAILABILITY_RESPONSE)
        avail = client.availability()
        assert len(avail) == 1
        assert avail[0].date == "2024-01"
        assert "metropolitan" in avail[0].stop_and_search


class TestCaching:
    def test_second_call_uses_cache(self, client, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        # First call hits the mock
        client.forces.list()
        # Second call should use cache — no additional mock response needed
        forces = client.forces.list()
        assert len(forces) == 2
