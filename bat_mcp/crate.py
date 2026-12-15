"""Read what an analysis needs from its RO-Crate file."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True, kw_only=True)
class Input:
    name: str
    kind: str  # "Text", "Integer" or "Boolean", as written in the file
    description: str | None
    required: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class Analysis:
    name: str
    title: str
    description: str
    inputs: tuple[Input, ...]


def load_all(folder: Path) -> list[Analysis]:
    """Load every analysis: one subfolder each, with a ro-crate-metadata.json inside."""
    return [_load(path) for path in sorted(folder.glob("*/ro-crate-metadata.json"))]


def _load(path: Path) -> Analysis:
    entries: dict[str, dict[str, Any]] = {
        e["@id"]: e for e in json.loads(path.read_text(encoding="utf-8"))["@graph"]
    }
    root = entries["./"]
    workflow = entries[root["mainEntity"]["@id"]]
    return Analysis(
        name=path.parent.name.replace("-", "_"),
        title=root["name"],
        description=root["description"],
        inputs=tuple(_input(entries[ref["@id"]]) for ref in workflow["input"]),
    )


def _input(entry: dict[str, Any]) -> Input:
    return Input(
        name=entry["name"],
        kind=entry["additionalType"],
        description=entry.get("description"),
        required=str(entry.get("valueRequired", "true")).lower() != "false",
    )
