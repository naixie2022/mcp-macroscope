"""MCP server entry point. Tools are registered below."""

from __future__ import annotations

import asyncio
import json
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from .edgar.lookup import lookup_company

server: Server = Server("mcp-macroscope")


@server.list_tools()
async def _list_tools() -> list[Tool]:
    return [
        Tool(
            name="lookup_company",
            description=(
                "Look up SEC-registered companies by ticker or name. "
                "Returns CIK (10-digit, zero-padded), ticker, and legal title. "
                "Use the returned CIK with the other EDGAR tools."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Ticker (e.g. 'NVDA') or company name (e.g. 'Tesla').",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max matches to return (1-25).",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 25,
                    },
                },
                "required": ["query"],
            },
        ),
    ]


@server.call_tool()
async def _call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    if name == "lookup_company":
        matches = await lookup_company(
            query=arguments["query"],
            limit=int(arguments.get("limit", 5)),
        )
        payload = [m.to_dict() for m in matches]
        return [TextContent(type="text", text=json.dumps(payload, indent=2))]
    raise ValueError(f"unknown tool: {name}")


async def _run() -> None:
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


def main() -> None:
    asyncio.run(_run())


if __name__ == "__main__":
    main()
