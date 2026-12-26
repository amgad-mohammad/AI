"""Plain Python functions the LLM may call (Chapter 8). Each one is a safe, narrow door into the DB."""

from langchain_core.tools import tool

from shop_ai.config import get_settings
from shop_ai.db import connect, query


def _conn():
    return connect(get_settings().db_path)


@tool
def get_order_status(order_id: int) -> dict:
    """Look up one order by its number. Returns status, total and expected delivery date."""
    rows = query(_conn(),
                 "SELECT id, status, total, created_at, expected_date FROM orders WHERE id = ?",
                 (order_id,))
    return rows[0] if rows else {"error": f"Order {order_id} was not found"}


@tool
def find_products(category: str = "", max_price: float = 0) -> list[dict]:
    """List products. Optional filters: category (e.g. Bags, Laptops) and max_price (0 = no limit)."""
    sql, params = "SELECT id, name, category, price FROM products WHERE 1=1", []
    if category:
        sql += " AND lower(category) = lower(?)"
        params.append(category)
    if max_price:
        sql += " AND price <= ?"
        params.append(max_price)
    return query(_conn(), sql + " ORDER BY price LIMIT 10", tuple(params))


@tool
def customer_orders(customer_name: str) -> list[dict]:
    """List the latest orders of a customer, searched by (part of) the customer's name."""
    return query(_conn(), """SELECT o.id, o.status, o.total, o.created_at FROM orders o
                             JOIN customers c ON c.id = o.customer_id
                             WHERE c.name LIKE ? ORDER BY o.created_at DESC LIMIT 5""",
                 (f"%{customer_name}%",))


READ_TOOLS = [get_order_status, find_products, customer_orders]


def cancel_order_in_db(order_id: int) -> dict:
    """The ONLY function that writes. It can cancel pending orders and nothing else.

    It is a plain function (not a @tool): a human must approve first (Chapter 15).
    """
    conn = connect(get_settings().db_path, readonly=False)
    with conn:
        cur = conn.execute("UPDATE orders SET status = 'cancelled' WHERE id = ? AND status = 'pending'",
                           (order_id,))
    conn.close()
    if cur.rowcount:
        return {"ok": True, "order_id": order_id, "status": "cancelled"}
    return {"ok": False, "order_id": order_id, "reason": "Only pending orders can be cancelled"}
