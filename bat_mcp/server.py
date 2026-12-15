"""Offer every analysis in a folder to an AI agent, as one MCP tool each."""

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

from bat_mcp.crate import Analysis, Input, load_all
from bat_mcp.request import InputError, prepare

DATA = Path(__file__).resolve().parent.parent / "data"
# Any other kind is offered as text, and reported as not checked.
JSON_TYPES = {"Integer": "integer", "Boolean": "boolean"}
NO_DESCRIPTION = (
    "The file does not describe this input. Ask the person what to enter. Do not guess."
)


def build_server(folder: Path) -> Server[Any]:
    analyses = {f"prepare_{a.name}": a for a in load_all(folder)}

    async def list_tools(_context: Any, _params: Any) -> types.ListToolsResult:
        return types.ListToolsResult(
            tools=[_tool(name, a) for name, a in analyses.items()]
        )

    async def call_tool(
        _context: Any, params: types.CallToolRequestParams
    ) -> types.CallToolResult:
        analysis = analyses.get(params.name)
        if analysis is None:
            return _error(f"There is no tool called {params.name}.")
        try:
            request = prepare(analysis, params.arguments or {})
        except InputError as error:
            return _error(str(error))
        text = types.TextContent(type="text", text=json.dumps(request, indent=2))
        return types.CallToolResult(content=[text], structured_content=request)

    return Server("bat-mcp-demo", on_list_tools=list_tools, on_call_tool=call_tool)


def _tool(name: str, analysis: Analysis) -> types.Tool:
    return types.Tool(
        name=name,
        description=f"{analysis.title}. {analysis.description} This tool checks the inputs and prepares a request. It does not run the analysis.",
        input_schema={
            "type": "object",
            "properties": {i.name: _property(i) for i in analysis.inputs},
            "required": [i.name for i in analysis.inputs if i.required],
        },
        annotations=types.ToolAnnotations(read_only_hint=True, open_world_hint=False),
    )


def _property(item: Input) -> dict[str, str]:
    return {
        "type": JSON_TYPES.get(item.kind, "string"),
        "description": item.description or NO_DESCRIPTION,
    }


def _error(message: str) -> types.CallToolResult:
    return types.CallToolResult(
        content=[types.TextContent(type="text", text=message)], is_error=True
    )


async def _main() -> None:
    server = build_server(DATA)
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


if __name__ == "__main__":
    if not DATA.exists():
        sys.exit("No analyses found. Run this first: uv run python -m bat_mcp.fetch")
    asyncio.run(_main())
