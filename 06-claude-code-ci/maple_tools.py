"""Maple's four tools: what the model reads to decide which tool to call. One job each, clear boundaries."""
from maple_data import REFUND_REASONS, find_customer, get_order, get_shipment, issue_refund

GET_ORDER_TOOL = {
    "name": "get_order",
    "description": (
        "Look up one Maple & Co. order by its order number. "
        "Use it whenever a customer asks about an order: where it is, what is in it, or when it arrives. "
        "Input: the order number, like A1001. It does not accept tracking numbers like PP-4821: use get_shipment. "
        "Returns the customer's name, the items, the price, the status, the arrival day and the tracking number, "
        "or an error."
    ),
    "input_schema": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "description": "The order number, like A1001"}},
        "required": ["order_id"],
    },
}

GET_SHIPMENT_TOOL = {
    "name": "get_shipment",
    "description": (
        "Track a parcel with the carrier, by its tracking number. "
        "Use it when the customer gives a tracking number, like PP-4821, or after get_order returned one. "
        "It does not accept order numbers like A1001: for those, use get_order. "
        "Returns the carrier, where the parcel is now and the arrival day, or an error."
    ),
    "input_schema": {
        "type": "object",
        "properties": {"tracking_number": {"type": "string", "description": "The tracking number, like PP-4821"}},
        "required": ["tracking_number"],
    },
}

FIND_CUSTOMER_TOOL = {
    "name": "find_customer",
    "description": (
        "Find a Maple & Co. customer by their email address. "
        "Use it when a customer gives their email and asks about their account or all of their orders. "
        "Input: the email address, like emma@example.com. It does not search by name or order number. "
        "Returns the customer ID, the name and a list of their order numbers, or an error."
    ),
    "input_schema": {
        "type": "object",
        "properties": {"email": {"type": "string", "description": "The customer's email, like emma@example.com"}},
        "required": ["email"],
    },
}

ISSUE_REFUND_TOOL = {
    "name": "issue_refund",
    "description": (
        "Refund money for one order. This moves money, so only use it when the customer asks for a refund "
        "and you have already looked up the order with get_order in this conversation. "
        "Input: the order number, the amount in US dollars (never more than the order's price), a reason code "
        "and a short reason in your own words. The reason code is exactly one of: "
        "damaged (it arrived broken or torn: ask for a photo), late (it arrived too late), "
        "wrong_item (it isn't what was ordered), changed_mind (the customer no longer wants it). "
        "Set to_gift_card to true to refund to a Maple gift card instead (the customer gets 10% extra). "
        "Returns a refund ID, the reason code and the status, or an error."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "description": "The order number, like A1003"},
            "amount": {"type": "number", "description": "The amount in US dollars, like 89.00"},
            "reason_code": {"type": "string", "enum": list(REFUND_REASONS), "description": "Why, like: damaged"},
            "reason": {"type": "string", "description": "A short reason, like: arrived torn"},
            "to_gift_card": {"type": "boolean", "description": "true: refund to a Maple gift card, with 10% extra"},
        },
        "required": ["order_id", "amount", "reason_code", "reason"],
    },
}

TOOLS = [GET_ORDER_TOOL, GET_SHIPMENT_TOOL, FIND_CUSTOMER_TOOL, ISSUE_REFUND_TOOL]

# Only Maple's MCP server offers this one (it writes to the human team's queue), so it is not in TOOLS.
HAND_TO_HUMAN_TOOL = {
    "name": "hand_to_human",
    "description": (
        "Hand the chat to a human on Maple's team. Use it when the customer asks for a person, when a rule blocks you, "
        "or when Maple's policy doesn't cover the request. The human can't see this chat, so the summary must stand on "
        "its own: the customer ID, the order, what the customer wants, the root cause, the amount, what you already "
        "did, and what you recommend. For a refund, also give the reason code: "
        "damaged, late, wrong_item or changed_mind. Returns a ticket number."
    ),
}


def run_tool(name: str, tool_input: dict) -> dict:
    """Run the tool the model asked for. Unknown tool: an error, never a guess."""
    if name == "get_order":
        return get_order(tool_input["order_id"])
    if name == "get_shipment":
        return get_shipment(tool_input["tracking_number"])
    if name == "find_customer":
        return find_customer(tool_input["email"])
    if name == "issue_refund":
        return issue_refund(tool_input["order_id"], tool_input["amount"], tool_input.get("reason_code", ""),
                            tool_input.get("reason", ""), tool_input.get("to_gift_card", False))
    return {"error": f"Unknown tool: {name}"}
