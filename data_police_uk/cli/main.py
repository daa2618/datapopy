"""datapopy CLI — query UK police data from the command line."""

from __future__ import annotations

import json
import sys

import click

from data_police_uk.client import PoliceClient


def _output(data: list | dict, fmt: str) -> None:
    """Format and print data."""
    if not data:
        click.echo("No results found.")
        return

    if fmt == "json":
        if isinstance(data, list):
            click.echo(json.dumps([d.model_dump() if hasattr(d, "model_dump") else d for d in data], indent=2))
        else:
            click.echo(json.dumps(data.model_dump() if hasattr(data, "model_dump") else data, indent=2))
    elif fmt == "csv":
        items = data if isinstance(data, list) else [data]
        if not items:
            return
        first = items[0].model_dump() if hasattr(items[0], "model_dump") else items[0]
        if isinstance(first, dict):
            keys = list(first.keys())
            click.echo(",".join(keys))
            for item in items:
                d = item.model_dump() if hasattr(item, "model_dump") else item
                click.echo(",".join(str(d.get(k, "")) for k in keys))
        else:
            for item in items:
                click.echo(str(item))
    elif fmt == "table":
        items = data if isinstance(data, list) else [data]
        if not items:
            return
        first = items[0].model_dump() if hasattr(items[0], "model_dump") else items[0]
        if isinstance(first, dict):
            keys = list(first.keys())
            widths = {k: max(len(k), *(len(str((i.model_dump() if hasattr(i, "model_dump") else i).get(k, ""))) for i in items)) for k in keys}
            header = " | ".join(k.ljust(widths[k]) for k in keys)
            click.echo(header)
            click.echo("-+-".join("-" * widths[k] for k in keys))
            for item in items:
                d = item.model_dump() if hasattr(item, "model_dump") else item
                click.echo(" | ".join(str(d.get(k, "")).ljust(widths[k]) for k in keys))


@click.group()
@click.option("--output", "-o", "fmt", type=click.Choice(["json", "csv", "table"]), default="json", help="Output format")
@click.option("--no-cache", is_flag=True, help="Disable response caching")
@click.pass_context
def app(ctx: click.Context, fmt: str, no_cache: bool) -> None:
    """datapopy — Query UK police data from the command line."""
    ctx.ensure_object(dict)
    ctx.obj["fmt"] = fmt
    ctx.obj["client"] = PoliceClient(cache=not no_cache)


@app.group()
def forces() -> None:
    """Police forces commands."""


@forces.command("list")
@click.pass_context
def forces_list(ctx: click.Context) -> None:
    """List all police forces."""
    _output(ctx.obj["client"].forces.list(), ctx.obj["fmt"])


@forces.command("get")
@click.argument("force_id")
@click.pass_context
def forces_get(ctx: click.Context, force_id: str) -> None:
    """Get details for a specific force."""
    _output(ctx.obj["client"].forces.get(force_id), ctx.obj["fmt"])


@forces.command("officers")
@click.argument("force_id")
@click.pass_context
def forces_officers(ctx: click.Context, force_id: str) -> None:
    """Get senior officers for a force."""
    _output(ctx.obj["client"].forces.senior_officers(force_id), ctx.obj["fmt"])


@app.group()
def crimes() -> None:
    """Crime data commands."""


@crimes.command("street")
@click.option("--lat", type=float, required=True, help="Latitude")
@click.option("--lng", type=float, required=True, help="Longitude")
@click.option("--date", default=None, help="Date in YYYY-MM format")
@click.option("--category", default="all-crime", help="Crime category")
@click.pass_context
def crimes_street(ctx: click.Context, lat: float, lng: float, date: str | None, category: str) -> None:
    """Get street-level crimes."""
    _output(ctx.obj["client"].crimes.street_level(category, lat=lat, lng=lng, date=date), ctx.obj["fmt"])


@crimes.command("categories")
@click.option("--date", default=None, help="Date in YYYY-MM format")
@click.pass_context
def crimes_categories(ctx: click.Context, date: str | None) -> None:
    """List crime categories."""
    _output(ctx.obj["client"].crimes.categories(date), ctx.obj["fmt"])


@crimes.command("last-updated")
@click.pass_context
def crimes_last_updated(ctx: click.Context) -> None:
    """Show when crime data was last updated."""
    date = ctx.obj["client"].crimes.last_updated()
    click.echo(date)


@app.group()
def neighbourhoods() -> None:
    """Neighbourhood commands."""


@neighbourhoods.command("list")
@click.argument("force_id")
@click.pass_context
def neighbourhoods_list(ctx: click.Context, force_id: str) -> None:
    """List neighbourhoods for a force."""
    _output(ctx.obj["client"].neighbourhoods.list(force_id), ctx.obj["fmt"])


@neighbourhoods.command("get")
@click.argument("force_id")
@click.argument("neighbourhood_id")
@click.pass_context
def neighbourhoods_get(ctx: click.Context, force_id: str, neighbourhood_id: str) -> None:
    """Get neighbourhood details."""
    _output(ctx.obj["client"].neighbourhoods.get(force_id, neighbourhood_id), ctx.obj["fmt"])


@neighbourhoods.command("boundary")
@click.argument("force_id")
@click.argument("neighbourhood_id")
@click.pass_context
def neighbourhoods_boundary(ctx: click.Context, force_id: str, neighbourhood_id: str) -> None:
    """Get neighbourhood boundary coordinates."""
    _output(ctx.obj["client"].neighbourhoods.boundary(force_id, neighbourhood_id), ctx.obj["fmt"])


@app.group("stop-search")
def stop_search() -> None:
    """Stop-and-search commands."""


@stop_search.command("by-area")
@click.option("--lat", type=float, required=True, help="Latitude")
@click.option("--lng", type=float, required=True, help="Longitude")
@click.option("--date", default=None, help="Date in YYYY-MM format")
@click.pass_context
def stop_search_by_area(ctx: click.Context, lat: float, lng: float, date: str | None) -> None:
    """Get stop-and-searches by area."""
    _output(ctx.obj["client"].stop_search.by_area(lat=lat, lng=lng, date=date), ctx.obj["fmt"])


@stop_search.command("by-force")
@click.option("--force", required=True, help="Force ID")
@click.option("--date", default=None, help="Date in YYYY-MM format")
@click.pass_context
def stop_search_by_force(ctx: click.Context, force: str, date: str | None) -> None:
    """Get stop-and-searches by force."""
    _output(ctx.obj["client"].stop_search.by_force(force, date=date), ctx.obj["fmt"])


@app.command()
@click.pass_context
def availability(ctx: click.Context) -> None:
    """Show data availability dates."""
    _output(ctx.obj["client"].availability(), ctx.obj["fmt"])


@app.group()
def cache() -> None:
    """Cache management commands."""


@cache.command("clear")
@click.option("--older-than", default=None, help="Only clear entries older than this (e.g. 7d, 24h)")
@click.pass_context
def cache_clear(ctx: click.Context, older_than: str | None) -> None:
    """Clear the response cache."""
    c = ctx.obj["client"].cache
    if c is None:
        click.echo("Cache is disabled.")
        return

    seconds = None
    if older_than:
        if older_than.endswith("d"):
            seconds = float(older_than[:-1]) * 86400
        elif older_than.endswith("h"):
            seconds = float(older_than[:-1]) * 3600
        else:
            seconds = float(older_than)

    count = c.clear(older_than=seconds)
    click.echo(f"Cleared {count} cache entries.")


if __name__ == "__main__":
    app()
