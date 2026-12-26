"""Turn the tools of any MCP server into LangChain tools (Chapter 16).

This is ~25 lines. It is what packages like langchain-mcp-adapters do for you.
"""

import json

from langchain_core.tools import StructuredTool
from mcp import Client


def _text(result) -> str:
    parts = [c.text for c in result.content if getattr(c, "type", "") == "text"]
    return "\n".join(parts)


async def load_mcp_tools(client: Client) -> list[StructuredTool]:
    """Ask the server what tools it has and wrap each one."""
    tools = []
    for t in (await client.list_tools()).tools:

        async def call(_name=t.name, **kwargs) -> str:
            result = await client.call_tool(_name, kwargs)
            if result.is_error:
                return f"Tool error: {_text(result)}"
            return _text(result)

        tools.append(StructuredTool(name=t.name, description=t.description or "",
                                    args_schema=t.input_schema, coroutine=call))
    return tools


def as_json(text: str):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text
