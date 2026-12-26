"""Chapter 16: use the shop MCP server from an agent. The server starts as a child process."""

import asyncio
import sys

from mcp import Client, StdioServerParameters

from shop_ai.lc_agent import build_agent
from shop_ai.llm import get_chat_model
from shop_ai.mcp_bridge import load_mcp_tools


async def main():
    params = StdioServerParameters(command=sys.executable, args=["-m", "shop_ai.mcp_server"])
    async with Client(params) as client:
        print("tools   :", [t.name for t in (await client.list_tools()).tools])
        print("resource:", [str(r.uri) for r in (await client.list_resources()).resources])
        agent = build_agent(get_chat_model(), await load_mcp_tools(client))
        out = await agent.ainvoke({"messages": [("user", "Which products in the Bags category do we sell?")]})
        print(out["messages"][-1].content)


asyncio.run(main())
