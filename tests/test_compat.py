"""Tests for v1 backward compatibility layer."""

from __future__ import annotations

import warnings
from unittest.mock import patch

import pytest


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


def _make_compat(cls_name, httpx_mock, **init_kwargs):
    """Create a compat class instance with cache disabled."""
    from data_police_uk import _compat

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        # Patch PoliceClient to disable cache
        with patch.object(_compat._CompatBase, "__init__", lambda self, **kw: (
            setattr(self, "_client", __import__("data_police_uk.client", fromlist=["PoliceClient"]).PoliceClient(cache=False)),
            setattr(self, "base_url", "https://data.police.uk/api"),
        )[-1]):
            cls = getattr(_compat, cls_name)
            return cls(**init_kwargs)


class TestDataPoliceUKCompat:
    def test_import_emits_deprecation(self):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            from data_police_uk._compat import DataPoliceUK
            DataPoliceUK()
            assert any("deprecated" in str(warning.message).lower() for warning in w)

    def test_list_of_forces(self, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        from data_police_uk._compat import DataPoliceUK

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            obj = DataPoliceUK()
            obj._client = __import__("data_police_uk.client", fromlist=["PoliceClient"]).PoliceClient(cache=False)
        forces = obj.LIST_OF_FORCES
        assert isinstance(forces, list)
        assert isinstance(forces[0], dict)
        assert forces[0]["id"] == "metropolitan"

    def test_all_names(self, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        from data_police_uk._compat import DataPoliceUK

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            obj = DataPoliceUK()
            obj._client = __import__("data_police_uk.client", fromlist=["PoliceClient"]).PoliceClient(cache=False)
        names = obj.ALL_NAMES
        assert "Metropolitan Police Service" in names

    def test_filter_for_force(self, httpx_mock):
        httpx_mock.add_response(json=FORCES_RESPONSE)
        from data_police_uk._compat import DataPoliceUK

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            obj = DataPoliceUK()
            obj._client = __import__("data_police_uk.client", fromlist=["PoliceClient"]).PoliceClient(cache=False)
        result = obj.filter_for_force("metropolitan")
        assert "metropolitan" in result


class TestCrimesDataCompat:
    def test_all_crime_categories(self, httpx_mock):
        httpx_mock.add_response(json=CRIME_CATEGORIES_RESPONSE)
        from data_police_uk._compat import CrimesData

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            cd = CrimesData()
            cd._client = __import__("data_police_uk.client", fromlist=["PoliceClient"]).PoliceClient(cache=False)
        cats = cd.ALL_CRIME_CATEGORIES
        assert isinstance(cats, list)
        assert cats[0]["url"] == "all-crime"

    def test_get_street_level_crimes_by_type(self, httpx_mock):
        httpx_mock.add_response(json=CRIMES_RESPONSE)
        from data_police_uk._compat import CrimesData

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            cd = CrimesData()
            cd._client = __import__("data_police_uk.client", fromlist=["PoliceClient"]).PoliceClient(cache=False)
        crimes = cd.get_street_level_crimes_by_type("shoplifting", lat=51.5, lng=-0.1, year="2024", month="01")
        assert isinstance(crimes, list)
        assert crimes[0]["category"] == "shoplifting"


class TestStopAndSearchesCompat:
    def test_get_stop_searches_for_coords(self, httpx_mock):
        httpx_mock.add_response(json=STOP_SEARCH_RESPONSE)
        from data_police_uk._compat import StopAndSearches

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            ss = StopAndSearches()
            ss._client = __import__("data_police_uk.client", fromlist=["PoliceClient"]).PoliceClient(cache=False)
        results = ss.get_stop_searches_for_coords(51.5, -0.1, year="2024", month="01")
        assert isinstance(results, list)
        assert results[0]["type"] == "Person search"


class TestNeighborhoodNotFoundAlias:
    def test_alias_exists(self):
        from data_police_uk._compat import NeighborhoodNotFound
        from data_police_uk.exceptions import NeighbourhoodNotFoundError

        # NeighborhoodNotFound should be the same class
        assert NeighborhoodNotFound is NeighbourhoodNotFoundError

    def test_importable_from_datapopy(self):
        from data_police_uk.datapopy import NeighborhoodNotFound
        assert NeighborhoodNotFound is not None
