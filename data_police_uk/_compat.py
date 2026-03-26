"""Backward-compatibility shims for v1 API.

These classes delegate to PoliceClient internally while preserving
the v1 class names, method signatures, property names, and return types
(raw dicts/lists). Importing these emits a DeprecationWarning.
"""

from __future__ import annotations

import warnings
from typing import Any, Dict, List, Optional, Union

from data_police_uk.client import PoliceClient


def _deprecation(old: str, new: str) -> None:
    warnings.warn(
        f"{old} is deprecated and will be removed in v3. Use {new} instead.",
        DeprecationWarning,
        stacklevel=3,
    )


def _to_dicts(models: list) -> list[dict]:
    """Convert a list of Pydantic models to a list of dicts."""
    return [m.model_dump() for m in models]


def _to_dict(model: Any) -> dict:
    """Convert a Pydantic model to a dict."""
    return model.model_dump() if model else {}


class _CompatBase:
    """Shared base providing a lazy PoliceClient."""

    def __init__(self, **kwargs: Any) -> None:
        # Accept and ignore v1 kwargs for compatibility
        self._client = PoliceClient(cache=True)
        self.base_url = "https://data.police.uk/api"


class DataPoliceUK(_CompatBase):
    """v1-compatible DataPoliceUK wrapper."""

    def __init__(self, **kwargs: Any) -> None:
        _deprecation("DataPoliceUK", "PoliceClient")
        super().__init__(**kwargs)
        self._forces: list[dict] | None = None

    @property
    def ALL_AVAILABLE_DATASETS(self) -> Optional[List[Dict[str, Any]]]:
        return _to_dicts(self._client.availability())

    def get_response(self, url: str, **kwargs: Any) -> Any:
        """Low-level request — delegates to transport."""
        return self._client._transport.get(url, kwargs.get("params"))

    @property
    def LIST_OF_FORCES(self) -> Optional[List[Dict[str, Any]]]:
        if self._forces is None:
            self._forces = _to_dicts(self._client.forces.list())
        return self._forces

    @property
    def ALL_NAMES(self) -> Optional[List[str]]:
        return [x.get("name") for x in self.LIST_OF_FORCES]

    @property
    def ALL_FORCE_IDS(self) -> Optional[List[str]]:
        return [x.get("id") for x in self.LIST_OF_FORCES]

    def filter_for_force(self, force: str) -> Optional[List[str]]:
        results = self._client.forces.search(force)
        return [f.id for f in results] if results else None

    def find_force_for_neighborhood_coords(self, lat: Union[str, float], lng: Union[str, float]) -> Any:
        result = self._client.neighbourhoods.locate(lat, lng)
        return _to_dict(result) if result else None

    @property
    def DATE_LAST_UPDATED(self) -> Optional[str]:
        import datetime

        date_str = self._client.crimes.last_updated()
        if date_str:
            date = datetime.datetime.strftime(
                datetime.datetime.strptime(date_str, "%Y-%m-%d"), "%d %B %Y"
            )
            return date
        return None


class DataForForce(_CompatBase):
    """v1-compatible DataForForce wrapper."""

    def __init__(self, force_id: str, **kwargs: Any) -> None:
        _deprecation("DataForForce", "PoliceClient().forces")
        super().__init__(**kwargs)
        self.force_id = force_id

    def get_data_for_force(self) -> Optional[Dict[str, Any]]:
        return _to_dict(self._client.forces.get(self.force_id))

    def get_all_senior_officers(self) -> Optional[List[Dict[str, Any]]]:
        return _to_dicts(self._client.forces.senior_officers(self.force_id))


class CrimesData(_CompatBase):
    """v1-compatible CrimesData wrapper."""

    def __init__(self, **kwargs: Any) -> None:
        _deprecation("CrimesData", "PoliceClient().crimes")
        super().__init__(**kwargs)
        self._default_lat = 51.509865
        self._default_lng = -0.118092

    @property
    def ALL_CRIME_CATEGORIES(self) -> Optional[List[Dict[str, Any]]]:
        return _to_dicts(self._client.crimes.categories())

    @property
    def ALL_CRIME_NAMES(self) -> Optional[List[str]]:
        return [x.get("name") for x in self.ALL_CRIME_CATEGORIES]

    @property
    def ALL_CRIME_IDS(self) -> Optional[List[str]]:
        return [x.get("url") for x in self.ALL_CRIME_CATEGORIES]

    def filter_crime_id_for_name(self, crime: str) -> Optional[List[str]]:
        results = self._client.crimes.search_categories(crime)
        return [c.url for c in results] if results else None

    def get_crime_url(self, crime_id: str) -> str:
        return f"{self.base_url}/crimes-street/{crime_id}"

    def _build_date(self, year: Any, month: Any) -> str | None:
        if month and year:
            return f"{year}-{str(month).zfill(2)}"
        return None

    def get_street_level_crimes_by_type(
        self,
        crime_id: str,
        lat: Union[str, float] = None,
        lng: Union[str, float] = None,
        year: Union[str, int] = None,
        month: Union[str, int] = None,
        location_id: Union[str, int] = None,
        bounding_box: Any = None,
    ) -> Optional[List[Dict[str, Any]]]:
        date = self._build_date(year, month)
        results = self._client.crimes.street_level(
            crime_id,
            lat=lat or self._default_lat,
            lng=lng if lng is not None else (self._default_lng if lat is None else None),
            date=date,
            location_id=location_id,
            bounding_box=bounding_box,
        )
        return _to_dicts(results) if results else None

    def get_all_street_level_crimes(
        self,
        lat: Union[str, float] = None,
        lng: Union[str, float] = None,
        year: Union[str, int] = None,
        month: Union[str, int] = None,
        location_id: Union[str, int] = None,
        bounding_box: Any = None,
    ) -> Optional[List[Dict[str, Any]]]:
        return self.get_street_level_crimes_by_type(
            "all-crime", lat, lng, year, month, location_id, bounding_box
        )

    def get_street_level_outcomes(
        self,
        lat: Union[str, float] = None,
        lng: Union[str, float] = None,
        year: Union[str, int] = None,
        month: Union[str, int] = None,
        location_id: Union[str, int] = None,
        bounding_box: Any = None,
    ) -> Optional[List[Dict[str, Any]]]:
        date = self._build_date(year, month)
        results = self._client.crimes.outcomes(
            lat=lat or self._default_lat,
            lng=lng if lng is not None else (self._default_lng if lat is None else None),
            date=date,
            location_id=location_id,
        )
        return _to_dicts(results) if results else None


class Neighborhoods(_CompatBase):
    """v1-compatible Neighborhoods wrapper."""

    def __init__(self, force_id: str, **kwargs: Any) -> None:
        _deprecation("Neighborhoods", "PoliceClient().neighbourhoods")
        super().__init__(**kwargs)
        self.force_id = force_id
        self.neighborhoods: list[dict] | None = None

    @property
    def ALL_NEIGHBORHOOD_IDS_AND_NAMES(self) -> Optional[List[Dict[str, Any]]]:
        if self.neighborhoods is None:
            self.neighborhoods = _to_dicts(self._client.neighbourhoods.list(self.force_id))
        return self.neighborhoods

    @property
    def ALL_NEIGHBORHOOD_NAMES(self) -> Optional[List[str]]:
        return [x.get("name") for x in self.ALL_NEIGHBORHOOD_IDS_AND_NAMES]

    @property
    def ALL_NEIGHBORHOOD_IDS(self) -> Optional[List[str]]:
        return [x.get("id") for x in self.ALL_NEIGHBORHOOD_IDS_AND_NAMES]

    def filter_neighborhood_id_for_name(self, neighborhood_name: str) -> Optional[List[Dict[str, Any]]]:
        results = self._client.neighbourhoods.search(self.force_id, neighborhood_name)
        return _to_dicts(results) if results else None

    def assert_neighborhood_id(self, neighborhood_id: Union[str, int]) -> None:
        ids = self.ALL_NEIGHBORHOOD_IDS
        assert neighborhood_id in ids, f"Neighborhood ID not found for force\nAvailable IDs: {', '.join(ids)}"

    def get_neighborhood_url(self, neighborhood_id: Union[str, int]) -> str:
        self.assert_neighborhood_id(neighborhood_id)
        return f"{self.base_url}/{self.force_id}/{neighborhood_id}"

    def get_specific_neighborhood_info(self, neighborhood_id: Union[str, int]) -> Optional[Dict[str, Any]]:
        self.assert_neighborhood_id(neighborhood_id)
        return _to_dict(self._client.neighbourhoods.get(self.force_id, str(neighborhood_id)))

    def get_neighborhood_boundary(self, neighborhood_id: Union[str, int]) -> Optional[List[Dict[str, Any]]]:
        self.assert_neighborhood_id(neighborhood_id)
        return _to_dicts(self._client.neighbourhoods.boundary(self.force_id, str(neighborhood_id)))

    def get_neighborhood_boundary_polygon(self, neighborhood_id: Union[str, int]) -> Any:
        self.assert_neighborhood_id(neighborhood_id)
        from data_police_uk.geo import boundary_to_polygon
        points = self._client.neighbourhoods.boundary(self.force_id, str(neighborhood_id))
        return boundary_to_polygon(points)

    @property
    def POLICE_FORCE_BOUNDARY(self) -> Any:
        from data_police_uk.geo import boundaries_to_geodataframe
        hoods = self._client.neighbourhoods.list(self.force_id)
        boundaries = {}
        names = {}
        for hood in hoods:
            pts = self._client.neighbourhoods.boundary(self.force_id, hood.id)
            if pts:
                boundaries[hood.id] = pts
                names[hood.id] = hood.name
        return boundaries_to_geodataframe(boundaries, names)

    def get_neighborhood_police_team(self, neighborhood_id: Union[str, int]) -> Optional[List[Dict[str, Any]]]:
        self.assert_neighborhood_id(neighborhood_id)
        return _to_dicts(self._client.neighbourhoods.team(self.force_id, str(neighborhood_id)))

    def get_neighborhood_events(self, neighborhood_id: Union[str, int]) -> Optional[List[Dict[str, Any]]]:
        self.assert_neighborhood_id(neighborhood_id)
        results = _to_dicts(self._client.neighbourhoods.events(self.force_id, str(neighborhood_id)))
        return results if results else None

    def get_neighborhood_priorities(self, neighborhood_id: Union[str, int]) -> Optional[List[Dict[str, Any]]]:
        self.assert_neighborhood_id(neighborhood_id)
        return _to_dicts(self._client.neighbourhoods.priorities(self.force_id, str(neighborhood_id)))


class StopAndSearches(_CompatBase):
    """v1-compatible StopAndSearches wrapper."""

    def __init__(self, **kwargs: Any) -> None:
        _deprecation("StopAndSearches", "PoliceClient().stop_search")
        super().__init__(**kwargs)

    def _build_date(self, year: Any, month: Any) -> str | None:
        if month and year:
            return f"{year}-{str(month).zfill(2)}"
        return None

    def get_stop_searches_for_coords(
        self,
        lat: Union[str, float],
        lng: Union[str, float],
        year: Union[str, int] = None,
        month: Union[str, int] = None,
    ) -> Optional[List[Dict[str, Any]]]:
        date = self._build_date(year, month)
        results = self._client.stop_search.by_area(lat=lat, lng=lng, date=date)
        return _to_dicts(results) if results else None

    def get_stop_searches_for_area(
        self,
        bounding_box: Any,
        year: Union[str, int] = None,
        month: Union[str, int] = None,
    ) -> Optional[List[Dict[str, Any]]]:
        date = self._build_date(year, month)
        results = self._client.stop_search.by_area(bounding_box=bounding_box, date=date)
        return _to_dicts(results) if results else None

    def get_stop_searches_for_location(
        self,
        location_id: Union[str, int],
        year: Union[str, int] = None,
        month: Union[str, int] = None,
    ) -> Optional[List[Dict[str, Any]]]:
        date = self._build_date(year, month)
        results = self._client.stop_search.at_location(location_id, date=date)
        return _to_dicts(results) if results else None

    def get_stop_searches_for_force(
        self,
        force_id: Union[str, int],
        year: Union[str, int] = None,
        month: Union[str, int] = None,
    ) -> Optional[List[Dict[str, Any]]]:
        date = self._build_date(year, month)
        results = self._client.stop_search.no_location(str(force_id), date=date)
        return _to_dicts(results) if results else None

    def get_stop_searches_reported_by_force(
        self,
        force_id: Union[str, int],
        year: Union[str, int] = None,
        month: Union[str, int] = None,
    ) -> Optional[List[Dict[str, Any]]]:
        date = self._build_date(year, month)
        results = self._client.stop_search.by_force(str(force_id), date=date)
        return _to_dicts(results) if results else None


# v1 exception alias
NeighborhoodNotFound = NeighbourhoodNotFoundError = None

# Import here to avoid circular; these are the v2 exceptions
from data_police_uk.exceptions import NeighbourhoodNotFoundError  # noqa: E402

# Alias for the v1 spelling
NeighborhoodNotFound = NeighbourhoodNotFoundError
