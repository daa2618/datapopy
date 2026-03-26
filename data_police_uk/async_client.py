"""Asynchronous PoliceClient — async mirror of the sync client."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from data_police_uk._base import build_location_params
from data_police_uk._fuzzy import best_match, search_by_stem
from data_police_uk._validation import validate_date, validate_force_id
from data_police_uk.cache import Cache
from data_police_uk.http import AsyncHTTPTransport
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


class _AsyncForcesNamespace:
    def __init__(self, transport: AsyncHTTPTransport) -> None:
        self._t = transport

    async def list(self) -> list[Force]:
        data = await self._t.get("/forces")
        return [Force.model_validate(item) for item in data] if data else []

    async def get(self, force_id: str) -> ForceDetail:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/forces/{fid}")
        return ForceDetail.model_validate(data)

    async def senior_officers(self, force_id: str) -> list[SeniorOfficer]:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/forces/{fid}/people")
        return [SeniorOfficer.model_validate(item) for item in data] if data else []

    async def search(self, query: str) -> list[Force]:
        forces = await self.list()
        names = [f.name for f in forces]
        matches = search_by_stem(names, query)
        if not matches:
            bm = best_match(names, query)
            matches = [bm] if bm else []
        return [f for f in forces if f.name in matches]


class _AsyncCrimesNamespace:
    def __init__(self, transport: AsyncHTTPTransport) -> None:
        self._t = transport

    async def categories(self, date: str | None = None) -> list[CrimeCategory]:
        params = {"date": validate_date(date)} if date else None
        data = await self._t.get("/crime-categories", params)
        return [CrimeCategory.model_validate(item) for item in data] if data else []

    async def street_level(
        self,
        category: str = "all-crime",
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        location_id: int | str | None = None,
        bounding_box: Sequence[Sequence[float | int | str]] | None = None,
    ) -> list[Crime]:
        params = build_location_params(lat, lng, date, location_id, bounding_box)
        data = await self._t.get(f"/crimes-street/{category}", params)
        return [Crime.model_validate(item) for item in data] if data else []

    async def at_location(
        self,
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        location_id: int | str | None = None,
    ) -> list[Crime]:
        params = build_location_params(lat, lng, date, location_id)
        data = await self._t.get("/crimes-at-location", params)
        return [Crime.model_validate(item) for item in data] if data else []

    async def no_location(self, category: str, force: str, date: str | None = None) -> list[Crime]:
        fid = validate_force_id(force)
        params: dict[str, Any] = {"force": fid, "category": category}
        if date:
            params["date"] = validate_date(date)
        data = await self._t.get("/crimes-no-location", params)
        return [Crime.model_validate(item) for item in data] if data else []

    async def outcomes(
        self,
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        location_id: int | str | None = None,
    ) -> list[CrimeOutcome]:
        params = build_location_params(lat, lng, date, location_id)
        data = await self._t.get("/outcomes-at-location", params)
        return [CrimeOutcome.model_validate(item) for item in data] if data else []

    async def outcome_for_crime(self, persistent_id: str) -> list[CrimeOutcome]:
        data = await self._t.get(f"/outcomes-for-crime/{persistent_id}")
        if data and isinstance(data, dict):
            outcomes = data.get("outcomes", [])
            return [CrimeOutcome.model_validate(item) for item in outcomes]
        return []

    async def last_updated(self) -> str:
        data = await self._t.get("/crime-last-updated")
        return data.get("date", "") if data else ""

    async def search_categories(self, query: str, date: str | None = None) -> list[CrimeCategory]:
        cats = await self.categories(date)
        names = [c.name for c in cats]
        matches = search_by_stem(names, query)
        if not matches:
            bm = best_match(names, query)
            matches = [bm] if bm else []
        return [c for c in cats if c.name in matches]


class _AsyncNeighbourhoodsNamespace:
    def __init__(self, transport: AsyncHTTPTransport) -> None:
        self._t = transport

    async def list(self, force_id: str) -> list[Neighbourhood]:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/{fid}/neighbourhoods")
        return [Neighbourhood.model_validate(item) for item in data] if data else []

    async def get(self, force_id: str, neighbourhood_id: str) -> NeighbourhoodDetail:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/{fid}/{neighbourhood_id}")
        return NeighbourhoodDetail.model_validate(data)

    async def boundary(self, force_id: str, neighbourhood_id: str) -> list[BoundaryPoint]:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/{fid}/{neighbourhood_id}/boundary")
        return [BoundaryPoint.model_validate(item) for item in data] if data else []

    async def team(self, force_id: str, neighbourhood_id: str) -> list[NeighbourhoodTeamMember]:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/{fid}/{neighbourhood_id}/people")
        return [NeighbourhoodTeamMember.model_validate(item) for item in data] if data else []

    async def events(self, force_id: str, neighbourhood_id: str) -> list[NeighbourhoodEvent]:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/{fid}/{neighbourhood_id}/events")
        return [NeighbourhoodEvent.model_validate(item) for item in data] if data else []

    async def priorities(self, force_id: str, neighbourhood_id: str) -> list[NeighbourhoodPriority]:
        fid = validate_force_id(force_id)
        data = await self._t.get(f"/{fid}/{neighbourhood_id}/priorities")
        return [NeighbourhoodPriority.model_validate(item) for item in data] if data else []

    async def locate(self, lat: float | str, lng: float | str) -> Force | None:
        params = build_location_params(lat, lng)
        data = await self._t.get("/locate-neighbourhood", params)
        if data and isinstance(data, dict):
            return Force.model_validate({"id": data.get("force", ""), "name": data.get("neighbourhood", "")})
        return None

    async def search(self, force_id: str, query: str) -> list[Neighbourhood]:
        hoods = await self.list(force_id)
        names = [n.name for n in hoods]
        matches = search_by_stem(names, query)
        if not matches:
            bm = best_match(names, query)
            matches = [bm] if bm else []
        return [n for n in hoods if n.name in matches]


class _AsyncStopSearchNamespace:
    def __init__(self, transport: AsyncHTTPTransport) -> None:
        self._t = transport

    async def by_area(
        self,
        *,
        lat: float | str | None = None,
        lng: float | str | None = None,
        date: str | None = None,
        bounding_box: Sequence[Sequence[float | int | str]] | None = None,
    ) -> list[StopAndSearch]:
        params = build_location_params(lat, lng, date, bounding_box=bounding_box)
        data = await self._t.get("/stops-street", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []

    async def at_location(self, location_id: int | str, date: str | None = None) -> list[StopAndSearch]:
        params = build_location_params(date=date, location_id=location_id)
        data = await self._t.get("/stops-at-location", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []

    async def no_location(self, force: str, date: str | None = None) -> list[StopAndSearch]:
        fid = validate_force_id(force)
        params: dict[str, Any] = {"force": fid}
        if date:
            params["date"] = validate_date(date)
        data = await self._t.get("/stops-no-location", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []

    async def by_force(self, force: str, date: str | None = None) -> list[StopAndSearch]:
        fid = validate_force_id(force)
        params: dict[str, Any] = {"force": fid}
        if date:
            params["date"] = validate_date(date)
        data = await self._t.get("/stops-force", params)
        return [StopAndSearch.model_validate(item) for item in data] if data else []


class AsyncPoliceClient:
    """Async client for the data.police.uk API.

    Usage::

        async with AsyncPoliceClient() as client:
            forces = await client.forces.list()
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

        self._transport = AsyncHTTPTransport(
            timeout=timeout,
            retries=retries,
            rate_limit=rate_limit,
            cache=_cache,
        )
        self._cache_instance = _cache

        self.forces = _AsyncForcesNamespace(self._transport)
        self.crimes = _AsyncCrimesNamespace(self._transport)
        self.neighbourhoods = _AsyncNeighbourhoodsNamespace(self._transport)
        self.stop_search = _AsyncStopSearchNamespace(self._transport)

    async def availability(self) -> list[DataAvailability]:
        data = await self._transport.get("/crimes-street-dates")
        return [DataAvailability.model_validate(item) for item in data] if data else []

    @property
    def cache(self) -> Cache | None:
        return self._cache_instance

    async def close(self) -> None:
        await self._transport.close()

    async def __aenter__(self) -> AsyncPoliceClient:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
