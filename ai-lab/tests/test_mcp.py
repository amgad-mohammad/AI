import sys

from langchain_core.messages import AIMessage
from mcp import Client, StdioServerParameters

from shop_ai.lc_agent import build_agent
from shop_ai.mcp_bridge import as_json, load_mcp_tools
from shop_ai.mcp_server import mcp
from tests.fakes import ScriptedChatModel


async def test_server_lists_tools_resources_prompts(db_path):
    async with Client(mcp) as c:
        assert {t.name for t in (await c.list_tools()).tools} == {
            "order_status", "list_products", "orders_of_customer"}
        assert [str(r.uri) for r in (await c.list_resources()).resources] == ["shop://schema"]
        assert (await c.list_prompts()).prompts[0].name == "support_reply"


async def test_call_tool_and_read_resource(db_path):
    async with Client(mcp) as c:
        r = await c.call_tool("order_status", {"order_id": 5531})
        assert as_json(r.content[0].text)["status"] == "shipped"
        schema = await c.read_resource("shop://schema")
        assert "CREATE TABLE orders" in schema.contents[0].text


async def test_bridge_makes_langchain_tools(db_path):
    async with Client(mcp) as c:
        tools = await load_mcp_tools(c)
        by_name = {t.name: t for t in tools}
        out = await by_name["order_status"].ainvoke({"order_id": 5531})
        assert as_json(out)["status"] == "shipped"


async def test_agent_uses_mcp_tools(db_path):
    async with Client(mcp) as c:
        tools = await load_mcp_tools(c)
        call = AIMessage(content="", tool_calls=[{"name": "order_status", "args": {"order_id": 5531}, "id": "1"}])
        llm = ScriptedChatModel(script=[call, "It is shipped."])
        out = await build_agent(llm, tools).ainvoke({"messages": [("user", "5531?")]})
        assert out["messages"][-1].content == "It is shipped."


async def test_real_stdio_subprocess(db_path):
    """Start the server as a separate process, exactly like a desktop app would."""
    params = StdioServerParameters(command=sys.executable, args=["-m", "shop_ai.mcp_server"],
                                   env={"DB_PATH": str(db_path)})
    async with Client(params) as c:
        r = await c.call_tool("order_status", {"order_id": 5531})
        assert as_json(r.content[0].text)["status"] == "shipped"
