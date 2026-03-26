"""Neighbourhood models."""

from __future__ import annotations

from pydantic import BaseModel


class Neighbourhood(BaseModel):
    id: str
    name: str


class Centre(BaseModel):
    latitude: str
    longitude: str


class NeighbourhoodDetail(BaseModel):
    id: str
    name: str
    url_force: str | None = None
    centre: Centre | None = None
    population: str | None = None
    contact_details: dict[str, str] = {}
    links: list[dict[str, str]] = []
    locations: list[dict[str, str]] = []


class BoundaryPoint(BaseModel):
    latitude: str
    longitude: str


class NeighbourhoodTeamMember(BaseModel):
    name: str
    rank: str
    bio: str | None = None
    contact_details: dict[str, str] = {}


class NeighbourhoodEvent(BaseModel):
    title: str | None = None
    type: str | None = None
    description: str | None = None
    address: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    contact_details: dict[str, str] = {}


class NeighbourhoodPriority(BaseModel):
    issue: str | None = None
    issue_date: str | None = None
    action: str | None = None
    action_date: str | None = None
