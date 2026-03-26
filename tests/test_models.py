"""Tests for Pydantic response models."""

from __future__ import annotations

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
    SeniorOfficer,
    StopAndSearch,
)


class TestForceModels:
    def test_force_parse(self):
        f = Force.model_validate({"id": "metropolitan", "name": "Metropolitan Police Service"})
        assert f.id == "metropolitan"
        assert f.name == "Metropolitan Police Service"

    def test_force_detail_parse(self):
        raw = {
            "id": "metropolitan",
            "name": "Metropolitan Police Service",
            "description": None,
            "url": "https://www.met.police.uk/",
            "telephone": "101",
            "engagement_methods": [
                {"type": "facebook", "title": "facebook", "description": None, "url": "https://facebook.com/met"}
            ],
        }
        fd = ForceDetail.model_validate(raw)
        assert fd.telephone == "101"
        assert len(fd.engagement_methods) == 1

    def test_senior_officer_optional_bio(self):
        so = SeniorOfficer.model_validate({"name": "John", "rank": "Commander"})
        assert so.bio is None


class TestCrimeModels:
    CRIME_JSON = {
        "id": 116087685,
        "category": "anti-social-behaviour",
        "location_type": "Force",
        "location": {
            "latitude": "51.492042",
            "street": {"id": 1685130, "name": "On or near Townsend Street"},
            "longitude": "-0.085627",
        },
        "context": "",
        "outcome_status": None,
        "persistent_id": "",
        "location_subtype": "",
        "month": "2024-01",
    }

    def test_crime_parse(self):
        c = Crime.model_validate(self.CRIME_JSON)
        assert c.id == 116087685
        assert c.location.street.name == "On or near Townsend Street"

    def test_crime_category(self):
        cc = CrimeCategory.model_validate({"url": "all-crime", "name": "All crime"})
        assert cc.url == "all-crime"

    def test_crime_outcome(self):
        raw = {
            "category": {"code": "no-further-action", "name": "Investigation complete"},
            "date": "2024-01",
            "person_id": None,
            "crime": self.CRIME_JSON,
        }
        co = CrimeOutcome.model_validate(raw)
        assert co.category.code == "no-further-action"
        assert co.crime is not None


class TestNeighbourhoodModels:
    def test_neighbourhood(self):
        n = Neighbourhood.model_validate({"id": "E05009317", "name": "Bethnal Green East"})
        assert n.id == "E05009317"

    def test_neighbourhood_detail(self):
        raw = {
            "id": "E05009317",
            "name": "Bethnal Green East",
            "url_force": "https://www.met.police.uk/area/your-area/met/Tower-Hamlets/Bethnal-Green-East",
            "centre": {"latitude": "51.5267", "longitude": "-0.0467528"},
            "population": "0",
            "contact_details": {"email": "test@met.police.uk"},
            "links": [],
            "locations": [],
        }
        nd = NeighbourhoodDetail.model_validate(raw)
        assert nd.centre.latitude == "51.5267"

    def test_boundary_point(self):
        bp = BoundaryPoint.model_validate({"latitude": "51.5", "longitude": "-0.1"})
        assert bp.latitude == "51.5"


class TestStopAndSearchModel:
    def test_parse(self):
        raw = {
            "age_range": "10-17",
            "outcome": "A no further action disposal",
            "involved_person": True,
            "self_defined_ethnicity": "Other",
            "gender": "Male",
            "legislation": "PACE 1984",
            "outcome_linked_to_object_of_search": False,
            "datetime": "2024-01-01T01:47:58+00:00",
            "removal_of_more_than_outer_clothing": False,
            "outcome_object": {"id": "bu-no-further-action", "name": "A no further action disposal"},
            "location": {
                "latitude": "51.509744",
                "street": {"id": 1490881, "name": "On or near Angel Lane"},
                "longitude": "-0.089208",
            },
            "operation": None,
            "officer_defined_ethnicity": "Other",
            "type": "Person search",
            "operation_name": None,
            "object_of_search": "Offensive weapons",
        }
        ss = StopAndSearch.model_validate(raw)
        assert ss.type == "Person search"
        assert ss.outcome_object.name == "A no further action disposal"


class TestAvailabilityModel:
    def test_parse_with_alias(self):
        raw = {"date": "2024-01", "stop-and-search": ["metropolitan", "btp"]}
        da = DataAvailability.model_validate(raw)
        assert da.date == "2024-01"
        assert "metropolitan" in da.stop_and_search
