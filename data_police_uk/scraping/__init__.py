"""Scraping module — requires optional dependencies: pip install datapopy[scraping].

Provides web scraping utilities for downloading data directly from the
data.police.uk website, including custom crime data downloads, boundary
KML files, and open/statistical datasets.
"""

try:
    from data_police_uk.scraping.downloads import (
        Boundaries,
        CustomDownload,
        OpenData,
        StatisticalData,
    )
except ImportError as e:
    raise ImportError(
        "Scraping features require additional dependencies. "
        "Install them with: pip install datapopy[scraping]"
    ) from e

__all__ = [
    "CustomDownload",
    "Boundaries",
    "OpenData",
    "StatisticalData",
]
