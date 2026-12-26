from ch03_ex1 import get_total_shipped

def test_orders():
    orders = [
        {"id": 1, "status": "shipped", "total": 100.0},
        {"id": 2, "status": "pending", "total": 50.0},
        {"id": 3, "status": "shipped", "total": 70.0},
    ]

    print(get_total_shipped(orders))

if __name__ == '__main__':
    test_orders()