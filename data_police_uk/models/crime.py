"""Crime data models."""

from __future__ import annotations

from pydantic import BaseModel

from data_police_uk.models.location import Location


class CrimeCategory(BaseModel):
    url: str
    name: str


class OutcomeStatus(BaseModel):
    category: str
    date: str


class Crime(BaseModel):
    id: int
    category: str
    location_type: str
    location: Location
    context: str = ""
    outcome_status: OutcomeStatus | None = None
    persistent_id: str = ""
    location_subtype: str = ""
    month: str


class OutcomeCategory(BaseModel):
    code: str
    name: str


class CrimeOutcome(BaseModel):
    category: OutcomeCategory
    date: str
    person_id: str | None = None
    crime: Crime | None = None
