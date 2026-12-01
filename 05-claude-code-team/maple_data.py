"""Maple & Co., a made-up outdoor-gear shop: fake customers, orders and parcels, and what our code can do with them."""

CUSTOMERS = {
    "emma@example.com": {"customer_id": "C-101", "name": "Emma", "orders": ["A1001"]},
    "liam@example.com": {"customer_id": "C-102", "name": "Liam", "orders": ["A1002"]},
    "olivia@example.com": {"customer_id": "C-103", "name": "Olivia", "orders": ["A1003"]},
    "noah@example.com": {"customer_id": "C-104", "name": "Noah", "orders": ["A1004"]},
    "lucas@example.com": {"customer_id": "C-105", "name": "Lucas", "orders": ["A1005", "A1006"]},
}

ORDERS = {
    "A1001": {"customer": "Emma", "items": ["Trail tent for two"], "price": 249.00,
              "status": "shipped", "arrives": "Friday", "tracking": "PP-4821"},
    "A1002": {"customer": "Liam", "items": ["Hiking boots", "Wool socks"], "price": 164.00,
              "status": "packing", "arrives": "Tuesday", "tracking": None},
    "A1003": {"customer": "Olivia", "items": ["Rain jacket"], "price": 89.00,
              "status": "delivered", "arrives": "already delivered", "tracking": "PP-3907"},
    "A1004": {"customer": "Noah", "items": ["Sleeping bag"], "price": 119.00,
              "status": "shipped", "arrives": "Monday", "tracking": "PP-5150"},
    "A1005": {"customer": "Lucas", "items": ["Touring kayak"], "price": 420.00,
              "status": "delivered", "arrives": "already delivered", "tracking": "PP-6342"},
    "A1006": {"customer": "Lucas", "items": ["Camping stove"], "price": 59.00,
              "status": "shipped", "arrives": "Monday", "tracking": "NP-7730"},
}

SHIPMENTS = {
    "PP-4821": {"carrier": "ParcelPost", "where": "Local depot", "arrives": "Friday"},
    "PP-3907": {"carrier": "ParcelPost", "where": "Delivered to the front door", "arrives": "already delivered"},
    "PP-5150": {"carrier": "ParcelPost", "where": "On the delivery van", "arrives": "Monday"},
    "PP-6342": {"carrier": "ParcelPost", "where": "Delivered to the front door", "arrives": "already delivered"},
    "NP-7730": {"carrier": "NorthPost", "status": 2, "eta": 1797854400},  # a second carrier: its own codes and a Unix time
}

REFUNDS = []  # refunds we "issued" in this run (a fake shop: no real money moves)
REFUND_REASONS = ("damaged", "late", "wrong_item", "changed_mind")  # every refund carries one: the only list


def get_order(order_id: str) -> dict:
    """Find one order by its number. Unknown number: return an error, never a guess."""
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return {"error": f"No order with number {order_id}"}
    return {"order_id": order_id, **order}


def get_shipment(tracking_number: str) -> dict:
    """Track one parcel by its tracking number."""
    shipment = SHIPMENTS.get(tracking_number.strip().upper())
    if shipment is None:
        return {"error": f"No parcel with tracking number {tracking_number}"}
    return {"tracking_number": tracking_number, **shipment}


def find_customer(email: str) -> dict:
    """Find a customer by email address."""
    customer = CUSTOMERS.get(email.strip().lower())
    if customer is None:
        return {"error": f"No customer with email {email}"}
    return customer


def issue_refund(order_id: str, amount: float, reason_code: str, reason: str) -> dict:
    """Record a refund. Never more than the order cost, and always with a known reason code."""
    code = str(reason_code).strip().lower()
    if code not in REFUND_REASONS:
        return {"error": f"Unknown reason code {reason_code!r}: use one of {', '.join(REFUND_REASONS)}"}
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return {"error": f"No order with number {order_id}"}
    if amount > order["price"]:
        return {"error": f"Refund of {amount} is more than the order cost ({order['price']})"}
    REFUNDS.append({"order_id": order_id, "amount": amount, "reason_code": code, "reason": reason})
    return {"refund_id": f"R-{len(REFUNDS)}", "order_id": order_id, "amount": amount, "reason_code": code,
            "status": "refund recorded"}


SYSTEM_PROMPT = (
    "You are the friendly support agent of Maple & Co., an outdoor-gear shop. "
    "Use your tools to look up facts. Never guess. Answer in one or two short sentences."
)
