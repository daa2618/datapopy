"""Synchronous PoliceClient — the main v2 entry point."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from data_police_uk._base import build_location_params
from data_police_uk._fuzzy import best_match, search_by_stem
from data_police_uk._validation import validate_date, validate_force_id
from data_police_uk.cache import Cache
from data_police_uk.http import HTTPTransport
from data_police_uk.models import (
    BoundaryPoint,
    Crime,
    CrimeCategory,
    CrimeOutcome,
    DataAvailability,
    Force,
    ForceDetail,
    Neighbourhood,
    NeighbourhoodDetail,
    NeighbourhoodEvent,
    NeighbourhoodPriority,
    NeighbourhoodTeamMember,
    SeniorOfficer,
    StopAndSearch,
)


class _ForcesNamespace:
    """Namespace for /forces endpoints."""

    def __init__(self, transport: HTTPTransport) -> None:
        self._t = transport

    def list(self) -> list[Force]:
        """List all police forces."""
        data = self._t.get("/forces")
        return [Force.model_validate(item) for item in data] if data else []

    def get(self, force_id: str) -> ForceDetail:
        """Get detailed information about a specific force."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/forces/{fid}")
        return ForceDetail.model_validate(data)

    def senior_officers(self, force_id: str) -> list[SeniorOfficer]:
        """Get senior officers for a force."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/forces/{fid}/people")
        return [SeniorOfficer.model_validate(item) for item in data] if data else []

    def search(self, query: str) -> list[Force]:
        """Fuzzy-search forces by name."""
        forces = self.list()
        names = [f.name for f in forces]
        matches = search_by_stem(names, query)
        if not matches:
            bm = best_match(names, query)
            matches = [bm] if bm else []
        return [f for f in forces if f.name in matches]


class _CrimesNamespace:
    """Namespace for crime endpoints."""

    def __init__(self, transport: HTTPTransport) -> None:
        self._t = transport

    def categories(self, date: str | None = None) -> list[CrimeCategory]:
        """List crime categories, optionally for a specific date."""
        params = {"date": validate_date(date)} if date else None
        data = self._t.get("/crime-categories", params)
        return [CrimeCategory.model_validate(item) for item in data] if data else []

    def street_level(
        self,
        category: str = "all-crime",
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        location_id: int | str | None = None,
        bounding_box: Sequence[Sequence[float | int | str]] | None = None,
    ) -> list[Crime]:
        """Get street-level crimes, optionally filtered by category."""
        params = build_location_params(lat, lng, date, location_id, bounding_box)
        data = self._t.get(f"/crimes-street/{category}", params)
        return [Crime.model_validate(item) for item in data] if data else []

    def at_location(
        self,
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        location_id: int | str | None = None,
    ) -> list[Crime]:
        """Get crimes at a specific location."""
        params = build_location_params(lat, lng, date, location_id)
        data = self._t.get("/crimes-at-location", params)
        return [Crime.model_validate(item) for item in data] if data else []

    def no_location(self, category: str, force: str, date: str | None = None) -> list[Crime]:
        """Get crimes with no location for a force."""
        fid = validate_force_id(force)
        params: dict[str, Any] = {"force": fid, "category": category}
        if date:
            params["date"] = validate_date(date)
        data = self._t.get("/crimes-no-location", params)
        return [Crime.model_validate(item) for item in data] if data else []

    def outcomes(
        self,
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        location_id: int | str | None = None,
    ) -> list[CrimeOutcome]:
        """Get outcomes at a location."""
        params = build_location_params(lat, lng, date, location_id)
        data = self._t.get("/outcomes-at-location", params)
        return [CrimeOutcome.model_validate(item) for item in data] if data else []

    def outcome_for_crime(self, persistent_id: str) -> list[CrimeOutcome]:
        """Get outcomes for a specific crime by its persistent ID."""
        data = self._t.get(f"/outcomes-for-crime/{persistent_id}")
        # API returns {"crime": {...}, "outcomes": [...]}
        if data and isinstance(data, dict):
            outcomes = data.get("outcomes", [])
            return [CrimeOutcome.model_validate(item) for item in outcomes]
        return []

    def last_updated(self) -> str:
        """Get the date when crime data was last updated."""
        data = self._t.get("/crime-last-updated")
        return data.get("date", "") if data else ""

    def search_categories(self, query: str, date: str | None = None) -> list[CrimeCategory]:
        """Fuzzy-search crime categories by name."""
        cats = self.categories(date)
        names = [c.name for c in cats]
        matches = search_by_stem(names, query)
        if not matches:
            bm = best_match(names, query)
            matches = [bm] if bm else []
        return [c for c in cats if c.name in matches]


class _NeighbourhoodsNamespace:
    """Namespace for neighbourhood endpoints."""

    def __init__(self, transport: HTTPTransport) -> None:
        self._t = transport

    def list(self, force_id: str) -> list[Neighbourhood]:
        """List all neighbourhoods for a force."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/{fid}/neighbourhoods")
        return [Neighbourhood.model_validate(item) for item in data] if data else []

    def get(self, force_id: str, neighbourhood_id: str) -> NeighbourhoodDetail:
        """Get detailed neighbourhood information."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/{fid}/{neighbourhood_id}")
        return NeighbourhoodDetail.model_validate(data)

    def boundary(self, force_id: str, neighbourhood_id: str) -> list[BoundaryPoint]:
        """Get boundary coordinates for a neighbourhood."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/{fid}/{neighbourhood_id}/boundary")
        return [BoundaryPoint.model_validate(item) for item in data] if data else []

    def team(self, force_id: str, neighbourhood_id: str) -> list[NeighbourhoodTeamMember]:
        """Get the neighbourhood policing team."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/{fid}/{neighbourhood_id}/people")
        return [NeighbourhoodTeamMember.model_validate(item) for item in data] if data else []

    def events(self, force_id: str, neighbourhood_id: str) -> list[NeighbourhoodEvent]:
        """Get neighbourhood events."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/{fid}/{neighbourhood_id}/events")
        return [NeighbourhoodEvent.model_validate(item) for item in data] if data else []

    def priorities(self, force_id: str, neighbourhood_id: str) -> list[NeighbourhoodPriority]:
        """Get neighbourhood policing priorities."""
        fid = validate_force_id(force_id)
        data = self._t.get(f"/{fid}/{neighbourhood_id}/priorities")
        return [NeighbourhoodPriority.model_validate(item) for item in data] if data else []

    def locate(self, lat: float | str, lng: float | str) -> Force | None:
        """Find the force responsible for a given location."""
        params = build_location_params(lat, lng)
        data = self._t.get("/locate-neighbourhood", params)
        if data and isinstance(data, dict):
            return Force.model_validate({"id": data.get("force", ""), "name": data.get("neighbourhood", "")})
        return None

    def search(self, force_id: str, query: str) -> list[Neighbourhood]:
        """Fuzzy-search neighbourhoods by name."""
        hoods = self.list(force_id)
        names = [n.name for n in hoods]
        matches = search_by_stem(names, query)
        if not matches:
            bm = best_match(names, query)
            matches = [bm] if bm else []
        return [n for n in hoods if n.name in matches]


class _StopSearchNamespace:
    """Namespace for stop-and-search endpoints."""

    def __init__(self, transport: HTTPTransport) -> None:
        self._t = transport

    def by_area(
        self,
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        bounding_box: Sequence[Sequence[float | int | str]] | None = None,
    ) -> list[StopAndSearch]:
        """Get stop-and-searches by coordinates or bounding box."""
        params = build_location_params(lat, lng, date, bounding_box=bounding_box)
        data = self._t.get("/stops-street", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []

    def at_location(
        self,
        location_id: int | str,
        date: str | None = None,
    ) -> list[StopAndSearch]:
        """Get stop-and-searches at a specific location."""
        params = build_location_params(date=date, location_id=location_id)
        data = self._t.get("/stops-at-location", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []

    def no_location(self, force: str, date: str | None = None) -> list[StopAndSearch]:
        """Get stop-and-searches with no location for a force."""
        fid = validate_force_id(force)
        params: dict[str, Any] = {"force": fid}
        if date:
            params["date"] = validate_date(date)
        data = self._t.get("/stops-no-location", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []

    def by_force(self, force: str, date: str | None = None) -> list[StopAndSearch]:
        """Get all stop-and-searches reported by a force."""
        fid = validate_force_id(force)
        params: dict[str, Any] = {"force": fid}
        if date:
            params["date"] = validate_date(date)
        data = self._t.get("/stops-force", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []


class PoliceClient:
    """Main synchronous client for the data.police.uk API.

    Usage::

        client = PoliceClient()
        forces = client.forces.list()
        crimes = client.crimes.street_level(lat=51.5, lng=-0.1, date="2024-01")
    """

    def __init__(
        self,
        *,
        cache: bool = True,
        cache_path: str | Path | None = None,
        cache_ttl: int = 86400,
        rate_limit: float = 15.0,
        timeout: float = 30.0,
        retries: int = 3,
    ) -> None:
        _cache = None
        if cache:
            _cache = Cache(
                path=cache_path or (Path.home() / ".datapopy" / "cache.db"),
                default_ttl=cache_ttl,
            )

        self._transport = HTTPTransport(
            timeout=timeout,
            retries=retries,
            rate_limit=rate_limit,
            cache=_cache,
        )
        self._cache_instance = _cache

        self.forces = _ForcesNamespace(self._transport)
        self.crimes = _CrimesNamespace(self._transport)
        self.neighbourhoods = _NeighbourhoodsNamespace(self._transport)
        self.stop_search = _StopSearchNamespace(self._transport)

    def availability(self) -> list[DataAvailability]:
        """Get data availability dates."""
        data = self._transport.get("/crimes-street-dates")
        return [DataAvailability.model_validate(item) for item in data] if data else []

    @property
    def cache(self) -> Cache | None:
        """Access the cache instance for manual management."""
        return self._cache_instance

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._transport.close()

    def __enter__(self) -> PoliceClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
