"""Start the server and use it once, as an AI agent would. No AI is involved here."""

import asyncio
import json

from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(
    command="uv", args=["run", "python", "-m", "bat_mcp.server"]
)
AREA = (
    "POLYGON ((11.5 50.9, 11.7 50.9, 11.7 51.0, 11.5 51.0, 11.5 50.9))"  # around Jena
)


async def main() -> None:
    async with Client(SERVER) as client:
        print("TOOLS THE AGENT SEES")
        for tool in (await client.list_tools()).tools:
            print(f"  {tool.name}: {', '.join(tool.input_schema['properties'])}")

        print("\nA GOOD REQUEST")
        good = {"aoi_wkt": AREA, "min_year": 2015, "max_year": 2025}
        result = await client.call_tool("prepare_terrestrial_n2k", good)
        print(json.dumps(result.structured_content, indent=2))

        print("\nA BAD REQUEST")
        bad = {"aoi_wkt": "near Jena", "min_year": "recent"}
        result = await client.call_tool("prepare_terrestrial_n2k", bad)
        print(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
