"""Check an agent's inputs and lay out the request. Nothing here can send it."""

from typing import Any

from shapely import from_wkt
from shapely.errors import ShapelyError

from bat_mcp.crate import Analysis, Input

# The limits of the map in the BMD platform: west, south, east, north.
EUROPE = (-25.0, 34.0, 45.0, 72.0)


class InputError(ValueError):
    """The inputs cannot be used. The message lists every problem."""


def prepare(analysis: Analysis, values: dict[str, Any]) -> dict[str, Any]:
    known = {i.name: i for i in analysis.inputs}
    problems = [
        f"{name}: this analysis has no such input"
        for name in values
        if name not in known
    ]
    for item in analysis.inputs:
        if item.name in values:
            problem = _problem(item, values[item.name])
        else:
            problem = "missing" if item.required else None
        if problem:
            problems.append(f"{item.name}: {problem}")
    if (
        not problems
        and {"min_year", "max_year"} <= values.keys()
        and values["min_year"] > values["max_year"]
    ):
        problems.append("min_year: later than max_year")
    if problems:
        raise InputError("\n".join(problems))
    return {
        "analysis": analysis.name,
        "sent": False,
        "next_step": "Show this to a person. They decide whether to run it.",
        "not_checked": {
            i.name: i.description or "The file does not describe this input."
            for i in analysis.inputs
            if i.name in values
            and i.kind not in ("Integer", "Boolean")
            and not _is_area(i)
        },
        "fields": {
            "dry_run": "true",
            **{f"param-{name}": _as_text(value) for name, value in values.items()},
        },
    }


def _problem(item: Input, value: Any) -> str | None:
    if item.kind == "Integer":
        return None if type(value) is int else "must be a whole number"
    if item.kind == "Boolean":
        return None if type(value) is bool else "must be true or false"
    if not isinstance(value, str) or not value.strip():
        return "must not be empty"
    return _area_problem(value) if _is_area(item) else None


def _is_area(item: Input) -> bool:
    return item.name.endswith("_wkt")


def _area_problem(wkt: str) -> str | None:
    try:
        shape = from_wkt(wkt)
    except ShapelyError:
        return "not a valid polygon"
    if (
        shape.geom_type not in ("Polygon", "MultiPolygon")
        or shape.is_empty
        or not shape.is_valid
    ):
        return "not a valid polygon"
    west, south, east, north = shape.bounds
    if west < EUROPE[0] or south < EUROPE[1] or east > EUROPE[2] or north > EUROPE[3]:
        return "outside Europe. Longitude comes first, then latitude"
    return None


def _as_text(value: Any) -> str:
    return str(value).lower() if isinstance(value, bool) else str(value)
