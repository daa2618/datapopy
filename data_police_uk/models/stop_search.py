"""Stop and search models."""

from __future__ import annotations

from pydantic import BaseModel

from data_police_uk.models.location import Location


class OutcomeObject(BaseModel):
    id: str
    name: str


class StopAndSearch(BaseModel):
    type: str | None = None
    datetime: str | None = None
    age_range: str | None = None
    gender: str | None = None
    self_defined_ethnicity: str | None = None
    officer_defined_ethnicity: str | None = None
    legislation: str | None = None
    object_of_search: str | None = None
    outcome: str | None = None
    outcome_object: OutcomeObject | None = None
    outcome_linked_to_object_of_search: bool | None = None
    removal_of_more_than_outer_clothing: bool | None = None
    involved_person: bool | None = None
    operation: str | None = None
    operation_name: str | None = None
    location: Location | None = None
