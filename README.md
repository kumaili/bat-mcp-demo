# Can an AI agent use a biodiversity analysis it has never seen?

The EU project [Biodiversity Meets Data](https://bmd-project.eu) runs analyses such as species distribution models. Each analysis comes with an [RO-Crate](https://www.researchobject.org/ro-crate/) file that lists its inputs. This small demo reads those files and offers every analysis to an AI agent as a tool, through the [Model Context Protocol](https://modelcontextprotocol.io) (MCP).

It **prepares** a request and shows it to a person. It has no code to send one.

This is an independent demo, not part of the project.

## Try it

```bash
uv sync
uv run python -m bat_mcp.fetch   # gets six input files from the project's public repository
uv run python try_it.py          # uses the server once, without any AI
uv run pytest
```

To use it from an AI agent, register this command as an MCP server: `uv run --directory /path/to/bat-mcp-demo python -m bat_mcp.server`

## How it works

| File | What it does |
|---|---|
| `bat_mcp/crate.py` | Reads the name, description and inputs of an analysis |
| `bat_mcp/request.py` | Checks the inputs and lays out the request |
| `bat_mcp/server.py` | Offers each analysis to the agent as one tool |
| `bat_mcp/fetch.py` | Downloads the real files, at one fixed version |

A new file in the folder becomes a new tool, without any new code. Only `fetch.py` names the six analyses, because it has to know what to download.

## What I learnt by trying it

I gave the tools to an AI agent and asked it three things (16 December 2026, one model, one or two tries each).

1. **A Natura 2000 overview for an area around Jena.** It chose the right analysis, filled in the area and the years, and said that nothing had been run.
2. **A freshwater analysis for the signal crayfish.** It stopped and asked. The freshwater file names its three inputs but does not describe them. The descriptions exist in the workflow file next to it, so the gap is small to close.
3. **Can the terrestrial species model be used for badgers?** It said the tool is meant for bats. The description says "workflow for bats", and in this project a BAT is a Biodiversity Analysis Tool. A person on the website would not be misled. An agent has only the text.

For an agent, the description is the interface.

## Limits

- A correct form is not a sensible question. The demo checks that an area is a polygon inside the platform's map of Europe, and that numbers are numbers. It cannot check a species identifier or a climate period, because the files give those rules only in words. The result lists what was not checked.
- It was never connected to the project's system.
- The files are from 2 December 2026 and may have changed since.

## Credit and licence

The input files belong to the Biodiversity Meets Data project ([bat-nicegui](https://github.com/Biodiversity-Meets-Data/bat-nicegui), EUPL 1.2). They are downloaded when you run the demo and are not stored here. The code in this repository is MIT licensed.

S.A.K. Raza, 2026
