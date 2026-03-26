"""Shared location models used across crime and stop-search responses."""

from __future__ import annotations

from pydantic import BaseModel


class Street(BaseModel):
    id: int
    name: str


class Location(BaseModel):
    latitude: str
    longitude: str
    street: Street
