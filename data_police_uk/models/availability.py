"""Data availability models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class DataAvailability(BaseModel):
    date: str
    stop_and_search: list[str] = Field(default=[], alias="stop-and-search")

    model_config = {"populate_by_name": True}
