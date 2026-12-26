"""Create data/shop.db from data/shop.sql.   Run: uv run python scripts/init_db.py"""

from shop_ai.config import get_settings
from shop_ai.db import connect, init_db, query

if __name__ == "__main__":
    path = get_settings().db_path
    init_db(path)
    conn = connect(path)
    counts = {t: query(conn, f"SELECT COUNT(*) AS n FROM {t}")[0]["n"]
              for t in ("customers", "products", "orders", "order_items")}
    print(f"Created {path}")
    print(counts)
