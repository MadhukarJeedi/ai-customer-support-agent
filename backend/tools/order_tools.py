
# backend/tools/order_tools.py

# Sample customer order database.
# This is mock data for assignment development.
ORDERS = {
    "ORD1001": {
        "customer": "Rahul",
        "product": "Laptop",
        "status": "Shipped",
        "amount": 55000,
        "estimated_delivery": "2026-12-31"
    },
    "ORD1002": {
        "customer": "Priya",
        "product": "Smartphone",
        "status": "Processing",
        "amount": 25000,
        "estimated_delivery": "2027-01-02"
    },
    "ORD1003": {
        "customer": "Arjun",
        "product": "Headphones",
        "status": "Delivered",
        "amount": 3000,
        "estimated_delivery": "2026-12-25"
    }
}


def get_order(order_id: str) -> dict:
    """
    Find an order using its order ID.
    """

    if not isinstance(order_id, str) or not order_id.strip():
        return {
            "success": False,
            "message": "Order ID is required."
        }

    order_id = order_id.strip().upper()

    order = ORDERS.get(order_id)

    if not order:
        return {
            "success": False,
            "message": f"No order found with ID {order_id}."
        }

    return {
        "success": True,
        "order_id": order_id,
        "details": order
    }


def get_all_orders() -> dict:
    """
    Return all available sample orders.
    """

    return {
        "success": True,
        "orders": ORDERS
    }
