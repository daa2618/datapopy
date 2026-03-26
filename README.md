# datapopy

`datapopy` is a Python wrapper for the public [data.police.uk](https://data.police.uk) API. It provides typed models, caching, rate limiting, sync + async clients, and a CLI for exploring UK policing data — forces, neighbourhoods, crimes, and stop-and-search reports.

## Features
- **Typed responses** — Pydantic v2 models with IDE autocomplete and validation
- **Sync + async clients** — `PoliceClient` and `AsyncPoliceClient`
- **Built-in caching** — SQLite disk cache (24h TTL) to avoid repeated API calls
- **Rate limiting** — Token-bucket limiter (15 req/s default) to respect API limits
- **CLI tool** — Query data from the command line: `datapopy forces list`
- **Fuzzy search** — Find forces, neighbourhoods, and crime categories by partial name
- **Geospatial** — Generate GeoDataFrames from boundary data (optional `geopandas`)
- **Backward compatible** — v1 class imports still work (with deprecation warnings)

## Requirements
- Python 3.12+
- Core dependencies (installed automatically): `httpx`, `pydantic`, `click`

## Installation

```bash
pip install datapopy                    # Core only
pip install datapopy[geo]               # + geopandas, shapely
pip install datapopy[scraping]          # + selenium, beautifulsoup4
pip install datapopy[fuzzy]             # + nltk (Snowball stemmer)
pip install datapopy[all]               # Everything
```

### From source
```bash
git clone https://github.com/daa2618/datapopy.git
cd datapopy
poetry install --all-extras
```

## Quickstart

```python
from data_police_uk import PoliceClient

client = PoliceClient()

# List all forces
forces = client.forces.list()
print(f"{len(forces)} police forces found")
print(forces[0].name)  # "Avon and Somerset Constabulary"

# Fuzzy search
met = client.forces.search("metropolitan")
```

## Working with crime data

```python
from data_police_uk import PoliceClient

client = PoliceClient()

# Street-level crimes around Leicester, January 2024
crimes = client.crimes.street_level(
    "shoplifting",
    lat=52.629729,
    lng=-1.131592,
    date="2024-01",
)

for crime in crimes:
    print(f"{crime.category} at {crime.location.street.name}")

# All crime categories
categories = client.crimes.categories()

# Outcomes at a location
outcomes = client.crimes.outcomes(lat=51.5, lng=-0.1, date="2024-01")
```

## Exploring neighbourhoods

```python
from data_police_uk import PoliceClient

client = PoliceClient()

# List neighbourhoods for Metropolitan Police
hoods = client.neighbourhoods.list("metropolitan")

# Get boundary coordinates
boundary = client.neighbourhoods.boundary("metropolitan", hoods[0].id)

# Convert to GeoDataFrame (requires pip install datapopy[geo])
from data_police_uk.geo import boundary_to_polygon
polygon = boundary_to_polygon(boundary)
```

## Stop and search data

```python
from data_police_uk import PoliceClient

client = PoliceClient()

stops = client.stop_search.by_area(lat=52.629729, lng=-1.131592, date="2024-03")
for stop in stops:
    print(f"{stop.type}: {stop.object_of_search} ({stop.outcome})")
```

## Async usage

```python
import asyncio
from data_police_uk import AsyncPoliceClient

async def main():
    async with AsyncPoliceClient() as client:
        forces = await client.forces.list()
        print(f"{len(forces)} forces")

asyncio.run(main())
```

## CLI

```bash
datapopy forces list
datapopy forces get metropolitan
datapopy crimes street --lat 51.5 --lng -0.1 --date 2024-01
datapopy crimes categories
datapopy neighbourhoods list metropolitan
datapopy stop-search by-area --lat 51.5 --lng -0.1
datapopy availability
datapopy cache clear --older-than 7d

# Output formats
datapopy -o csv forces list
datapopy -o table forces list
```

## API coverage

| Endpoint | Client Method |
| --- | --- |
| `/forces` | `client.forces.list()` |
| `/forces/{id}` | `client.forces.get(id)` |
| `/forces/{id}/people` | `client.forces.senior_officers(id)` |
| `/crime-categories` | `client.crimes.categories()` |
| `/crimes-street/{id}` | `client.crimes.street_level(category, ...)` |
| `/crimes-at-location` | `client.crimes.at_location(...)` |
| `/crimes-no-location` | `client.crimes.no_location(category, force)` |
| `/outcomes-at-location` | `client.crimes.outcomes(...)` |
| `/outcomes-for-crime/{id}` | `client.crimes.outcome_for_crime(id)` |
| `/crime-last-updated` | `client.crimes.last_updated()` |
| `/{force}/neighbourhoods` | `client.neighbourhoods.list(force)` |
| `/{force}/{id}` | `client.neighbourhoods.get(force, id)` |
| `/{force}/{id}/boundary` | `client.neighbourhoods.boundary(force, id)` |
| `/{force}/{id}/people` | `client.neighbourhoods.team(force, id)` |
| `/{force}/{id}/events` | `client.neighbourhoods.events(force, id)` |
| `/{force}/{id}/priorities` | `client.neighbourhoods.priorities(force, id)` |
| `/locate-neighbourhood` | `client.neighbourhoods.locate(lat, lng)` |
| `/stops-street` | `client.stop_search.by_area(...)` |
| `/stops-at-location` | `client.stop_search.at_location(id)` |
| `/stops-no-location` | `client.stop_search.no_location(force)` |
| `/stops-force` | `client.stop_search.by_force(force)` |
| `/crimes-street-dates` | `client.availability()` |

## Upgrading from v1

v1 imports still work but emit deprecation warnings:

```python
# v1 (deprecated)
from data_police_uk.datapopy import CrimesData
crimes = CrimesData()
data = crimes.get_all_street_level_crimes(lat=51.5, lng=-0.1)  # returns list[dict]

# v2 (recommended)
from data_police_uk import PoliceClient
client = PoliceClient()
data = client.crimes.street_level(lat=51.5, lng=-0.1)  # returns list[Crime]
```

## Development

```bash
poetry install --all-extras
poetry run pytest tests/ -v           # 83 tests
poetry run ruff check data_police_uk/
```

## FAQ
**Do I need an API key?**
No. The [data.police.uk](https://data.police.uk) API is open and does not require authentication.

**Is this an official wrapper?**
No. `datapopy` is a community project that builds on top of the public API.

## License
This project is distributed under the [MIT License](LICENSE).
