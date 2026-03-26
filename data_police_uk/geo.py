"""Geospatial helpers for boundary data. Requires the 'geo' extras: pip install datapopy[geo]."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from data_police_uk.models.neighbourhood import BoundaryPoint

if TYPE_CHECKING:
    import geopandas as gpd
    from shapely.geometry import Point, Polygon


def _require_geo() -> None:
    try:
        import shapely  # noqa: F401
        import geopandas  # noqa: F401
    except ImportError:
        raise ImportError(
            "Geospatial features require geopandas and shapely. "
            "Install them with: pip install datapopy[geo]"
        )


def boundary_to_polygon(points: list[BoundaryPoint]) -> Polygon:
    """Convert a list of BoundaryPoint models to a Shapely Polygon."""
    _require_geo()
    from shapely.geometry import Polygon as ShapelyPolygon

    coords = [(float(p.longitude), float(p.latitude)) for p in points]
    return ShapelyPolygon(coords)


def boundaries_to_geodataframe(
    boundaries: dict[str, list[BoundaryPoint]],
    names: dict[str, str] | None = None,
) -> gpd.GeoDataFrame:
    """Convert a dict of {neighbourhood_id: [BoundaryPoint, ...]} to a GeoDataFrame.

    Args:
        boundaries: Mapping of neighbourhood ID to boundary points.
        names: Optional mapping of neighbourhood ID to name.

    Returns:
        GeoDataFrame with columns: neighbourhood_id, name, geometry. CRS is EPSG:4326.
    """
    _require_geo()
    import geopandas as gpd_mod

    rows: list[dict[str, Any]] = []
    for nid, points in boundaries.items():
        poly = boundary_to_polygon(points)
        rows.append({
            "neighbourhood_id": nid,
            "name": names.get(nid, "") if names else "",
            "geometry": poly,
        })

    return gpd_mod.GeoDataFrame(rows, crs="EPSG:4326")


def point_in_boundary(lat: float, lng: float, polygon: Polygon) -> bool:
    """Check if a point (lat, lng) falls within a Shapely Polygon."""
    _require_geo()
    from shapely.geometry import Point as ShapelyPoint

    return polygon.contains(ShapelyPoint(lng, lat))


def crimes_to_geodataframe(crimes: list[Any]) -> gpd.GeoDataFrame:
    """Convert a list of Crime models to a GeoDataFrame with point geometry."""
    _require_geo()
    import geopandas as gpd_mod
    from shapely.geometry import Point as ShapelyPoint

    rows = []
    for crime in crimes:
        loc = crime.location
        rows.append({
            "id": crime.id,
            "category": crime.category,
            "month": crime.month,
            "street": loc.street.name,
            "geometry": ShapelyPoint(float(loc.longitude), float(loc.latitude)),
        })

    return gpd_mod.GeoDataFrame(rows, crs="EPSG:4326")
