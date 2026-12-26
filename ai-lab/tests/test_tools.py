from shop_ai.tools import customer_orders, find_products, get_order_status


def test_order_status(db_path):
    r = get_order_status.invoke({"order_id": 5531})
    assert r["status"] == "shipped"


def test_missing_order(db_path):
    assert "error" in get_order_status.invoke({"order_id": 1})


def test_find_products_filters(db_path):
    rows = find_products.invoke({"category": "bags", "max_price": 500})
    assert [r["name"] for r in rows] == ["Slim Laptop Sleeve 15"]


def test_customer_orders(db_path):
    assert customer_orders.invoke({"customer_name": "Nour"})
