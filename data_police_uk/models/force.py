"""Police force models."""

from __future__ import annotations

from pydantic import BaseModel


class Force(BaseModel):
    id: str
    name: str


class EngagementMethod(BaseModel):
    type: str | None = None
    title: str | None = None
    description: str | None = None
    url: str | None = None


class ForceDetail(BaseModel):
    id: str
    name: str
    description: str | None = None
    url: str | None = None
    telephone: str | None = None
    engagement_methods: list[EngagementMethod] = []


class SeniorOfficer(BaseModel):
    name: str
    rank: str
    bio: str | None = None
