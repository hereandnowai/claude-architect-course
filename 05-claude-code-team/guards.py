"""Rules the agent can't break. Hooks are our own code: the Agent SDK runs them before and after Claude's tool calls."""
import json
from datetime import datetime, timezone

from maple_data import REFUND_REASONS

REFUND_LIMIT = 150.00  # Maple's rule: a bigger refund needs a human
verified = {}          # who find_customer confirmed in this chat: their customer ID and their orders


def deny(reason: str) -> dict:
    """The PreToolUse answer that stops a tool call. Claude reads the reason."""
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny", "permissionDecisionReason": reason}}


def read_result(tool_response) -> dict:
    """An MCP tool's result is a list of content blocks; ours hold one JSON text."""
    try:
        return json.loads(tool_response[0]["text"])
    except (TypeError, KeyError, IndexError, ValueError):
        return {}


async def refund_limit(input_data, tool_use_id, context):
    """PreToolUse on issue_refund: never more than the limit, whatever the prompt or the customer says."""
    amount = float(input_data["tool_input"].get("amount", 0))
    if amount > REFUND_LIMIT:
        print(f"Hook refund_limit: DENIED ${amount:.2f} (the limit is ${REFUND_LIMIT:.0f})")
        return deny(f"Refunds over ${REFUND_LIMIT:.0f} need a human. No money was moved. "
                    "Call hand_to_human with a summary and the reason code, "
                    "then tell the customer a team member will help.")
    return {}  # no opinion: the call goes ahead


def reason_code_problem(tool_input: dict) -> str | None:
    """Why a refund call's reason code is not OK, or None if it is. Shared by both refund hooks."""
    code = str(tool_input.get("reason_code", "")).strip().lower()
    if code in REFUND_REASONS:
        return None
    return (f"Every refund needs a reason code: one of {', '.join(REFUND_REASONS)}. No money was moved. "
            "Ask the customer what went wrong, then call issue_refund again with the right code.")


async def reason_code_known(input_data, tool_use_id, context):
    """PreToolUse on issue_refund: no refund without one of Maple's reason codes."""
    problem = reason_code_problem(input_data["tool_input"])
    if problem:
        print(f"Hook reason_code_known: DENIED, reason code {input_data['tool_input'].get('reason_code')!r}")
        return deny(problem)
    return {}


async def remember_customer(input_data, tool_use_id, context):
    """PostToolUse on find_customer: remember who the customer is, and which orders are theirs."""
    found = read_result(input_data["tool_response"])
    if found.get("customer_id"):
        verified.update(found)
        print(f"Hook remember_customer: verified {found['name']} ({found['customer_id']}), orders {found['orders']}")
    return {}


async def verified_first(input_data, tool_use_id, context):
    """PreToolUse on issue_refund: money moves only for a verified customer's own order."""
    order_id = input_data["tool_input"].get("order_id", "").strip().upper()
    if order_id not in verified.get("orders", []):
        print(f"Hook verified_first: DENIED, {order_id} is not an order of a verified customer")
        return deny("First verify the customer: ask for their email and call find_customer. "
                    "Refunds are only for the verified customer's own orders.")
    return {}


NORTHPOST_STATUS = {1: "Label created", 2: "In transit", 3: "At the local depot", 4: "Out for delivery", 5: "Delivered"}


async def clean_shipment(input_data, tool_use_id, context):
    """PostToolUse on get_shipment: NorthPost's codes and Unix times become the same words ParcelPost uses."""
    raw = read_result(input_data["tool_response"])
    if raw.get("carrier") != "NorthPost":
        return {}  # already clean
    clean = {"tracking_number": raw["tracking_number"], "carrier": "NorthPost",
             "where": NORTHPOST_STATUS.get(raw["status"], "Unknown"),
             "arrives": datetime.fromtimestamp(raw["eta"], timezone.utc).strftime("%A")}
    print(f"Hook clean_shipment: {raw} -> {clean}")
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                   "updatedToolOutput": [{"type": "text", "text": json.dumps(clean)}]}}
