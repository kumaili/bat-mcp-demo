"""An invented analysis, so the tests need no files from the real project."""

import json
from pathlib import Path

import pytest


def parameter(
    name: str, kind: str, description: str | None = None, required: str | None = "true"
) -> dict[str, str]:
    entry = {
        "@id": f"#{name}",
        "@type": "FormalParameter",
        "additionalType": kind,
        "name": name,
    }
    if description is not None:
        entry["description"] = description
    if required is not None:
        entry["valueRequired"] = required
    return entry


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A folder laid out like the real one: one subfolder per analysis."""
    inputs = [
        parameter("area_wkt", "Text", "Survey area as a WKT polygon."),
        parameter("year", "Integer", "Year of the survey."),
        parameter("with_map", "Boolean", "Whether to draw a map.", required="false"),
        parameter("habitat", "Text", required=None),  # as bare as some real ones
    ]
    graph = [
        {
            "@id": "ro-crate-metadata.json",
            "@type": "CreativeWork",
            "about": {"@id": "./"},
        },
        {
            "@id": "./",
            "@type": "Dataset",
            "name": "Moss survey",
            "description": "Counts mosses.",
            "mainEntity": {"@id": "workflow.yaml"},
        },
        {
            "@id": "workflow.yaml",
            "@type": ["File", "ComputationalWorkflow"],
            "input": [{"@id": p["@id"]} for p in inputs],
            "output": [{"@id": "#report"}],
        },
        *inputs,
        parameter("report", "File", "The finished report.", required="false"),
    ]
    crate = tmp_path / "moss-survey" / "ro-crate-metadata.json"
    crate.parent.mkdir()
    crate.write_text(json.dumps({"@graph": graph}))
    return tmp_path
