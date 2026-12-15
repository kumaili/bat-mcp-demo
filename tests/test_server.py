"""Talk to the server the way an AI agent does."""

import asyncio
from pathlib import Path
from typing import Any

from mcp import Client

from bat_mcp.server import build_server

JENA = "POLYGON ((11.5 50.9, 11.7 50.9, 11.7 51.0, 11.5 51.0, 11.5 50.9))"


def tools(folder: Path) -> list[Any]:
    async def ask() -> list[Any]:
        async with Client(build_server(folder)) as client:
            return (await client.list_tools()).tools

    return asyncio.run(ask())


def call(folder: Path, name: str, values: dict[str, Any]) -> Any:
    async def ask() -> Any:
        async with Client(build_server(folder)) as client:
            return await client.call_tool(name, values)

    return asyncio.run(ask())


def test_each_analysis_becomes_one_tool(folder: Path) -> None:
    assert [t.name for t in tools(folder)] == ["prepare_moss_survey"]


def test_the_agent_sees_names_kinds_and_descriptions_from_the_file(
    folder: Path,
) -> None:
    schema = tools(folder)[0].input_schema
    assert schema["properties"]["year"] == {
        "type": "integer",
        "description": "Year of the survey.",
    }
    assert schema["required"] == ["area_wkt", "year", "habitat"]


def test_the_agent_is_told_when_the_file_does_not_describe_an_input(
    folder: Path,
) -> None:
    schema = tools(folder)[0].input_schema
    assert "Ask the person" in schema["properties"]["habitat"]["description"]


def test_the_tool_says_it_sends_nothing(folder: Path) -> None:
    tool = tools(folder)[0]
    assert "does not run" in tool.description
    assert tool.annotations.read_only_hint is True


def test_a_good_call_returns_the_prepared_request(folder: Path) -> None:
    result = call(
        folder,
        "prepare_moss_survey",
        {"area_wkt": JENA, "year": 2024, "habitat": "wall"},
    )
    assert not result.is_error
    assert result.structured_content["fields"]["param-year"] == "2024"


def test_a_bad_call_comes_back_as_an_error_the_agent_can_read(folder: Path) -> None:
    result = call(
        folder,
        "prepare_moss_survey",
        {"area_wkt": "near Jena", "year": 2024, "habitat": "wall"},
    )
    assert result.is_error
    assert "area_wkt: not a valid polygon" in result.content[0].text


def test_an_unknown_tool_comes_back_as_an_error(folder: Path) -> None:
    result = call(folder, "prepare_nothing", {})
    assert result.is_error


def test_a_new_file_with_an_unfamiliar_kind_of_input_still_becomes_a_tool(
    folder: Path,
) -> None:
    text = (folder / "moss-survey" / "ro-crate-metadata.json").read_text()
    new = folder / "fern-survey" / "ro-crate-metadata.json"
    new.parent.mkdir()
    new.write_text(text.replace('"Integer"', '"Float"'))
    assert [t.name for t in tools(folder)] == [
        "prepare_fern_survey",
        "prepare_moss_survey",
    ]
    result = call(
        folder,
        "prepare_fern_survey",
        {"area_wkt": JENA, "year": "2024.5", "habitat": "wall"},
    )
    assert "year" in result.structured_content["not_checked"]
