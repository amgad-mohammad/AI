

def get_total_shipped(orders):
    total = 0
    for order in orders:
        if order.get("status") == "shipped":
            total += order.get("total", 0)
    return total


def main():
    orders = [
        {"id": 1, "status": "shipped", "total": 100.0},
        {"id": 2, "status": "pending", "total": 50.0},
        {"id": 3, "status": "shipped", "total": 70.0},
    ]

    result=get_total_shipped(orders)
    print(result)

if __name__ == "__main__":
    print("The value of __name__ is:", __name__)
    main()