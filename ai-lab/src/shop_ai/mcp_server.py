"""The shop as an MCP server (Chapter 16).

Run over stdio (for desktop apps):   uv run python -m shop_ai.mcp_server
Run over HTTP (for other programs):  uv run python -m shop_ai.mcp_server --http
"""

import sys

from mcp.server.mcpserver import MCPServer

from shop_ai.config import get_settings
from shop_ai.db import connect, schema_text
from shop_ai.tools import customer_orders, find_products, get_order_status

mcp = MCPServer("shop", instructions="Read-only access to an online shop: orders and products.")


@mcp.tool()
def order_status(order_id: int) -> dict:
    """Look up one order by its number. Returns status, total and expected delivery date."""
    return get_order_status.invoke({"order_id": order_id})


@mcp.tool()
def list_products(category: str = "", max_price: float = 0) -> list[dict]:
    """List products. Optional filters: category (e.g. Bags, Laptops) and max_price (0 = no limit)."""
    return find_products.invoke({"category": category, "max_price": max_price})


@mcp.tool()
def orders_of_customer(customer_name: str) -> list[dict]:
    """List the latest orders of a customer, searched by (part of) the customer's name."""
    return customer_orders.invoke({"customer_name": customer_name})


@mcp.resource("shop://schema")
def db_schema() -> str:
    """The CREATE TABLE statements of the shop database."""
    return schema_text(connect(get_settings().db_path))


@mcp.prompt()
def support_reply(order_id: int) -> str:
    """A ready-made prompt: write a polite status message for one order."""
    return (f"Look up order {order_id} with the order_status tool, then write a short, polite "
            "message to the customer about where their order is.")


if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run(transport="streamable-http")  # default address: http://127.0.0.1:8000/mcp
    else:
        mcp.run()  # stdio
