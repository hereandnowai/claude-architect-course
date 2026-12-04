"""Our own checks on an extracted record, with no AI. Two kinds: a retry can fix it, or only a person can."""
import re
from datetime import date

from maple_data import ORDERS


def fixable(record: dict, form: str) -> list[str]:
    """Errors Claude can fix by looking again: the information is on the form, the record has it wrong."""
    errors = []
    order_id = record["order_id"]
    if order_id is not None and not re.fullmatch(r"A\d{4}", order_id):
        errors.append(f"order_id {order_id!r} is not an order number: the letter A and four digits, like A1001.")
    if record["purchased_on"] is not None:
        try:
            date.fromisoformat(record["purchased_on"])
        except ValueError:
            errors.append(f"purchased_on {record['purchased_on']!r} is not a date like 2026-09-30.")
    if record["reason_code"] == "other" and not record["reason_detail"]:
        errors.append("reason_code is other, so reason_detail must say the reason.")
    quote = record["reason_quote"]
    if quote and " ".join(quote.split()).lower() not in " ".join(form.split()).lower():
        errors.append("reason_quote is not on the form word for word: copy it exactly.")
    prices = [i["unit_price"] for i in record["items"]]
    if prices and None not in prices:
        total = round(sum(i["quantity"] * i["unit_price"] for i in record["items"]), 2)
        if record["calculated_total"] != total:
            errors.append(f"calculated_total is {record['calculated_total']}, but the items add up to {total}.")
    return errors


def for_a_person(record: dict) -> list[str]:
    """Problems in the form itself. Asking again can't help: a person looks at it."""
    reasons = []
    order = ORDERS.get(record["order_id"] or "")
    if record["order_id"] is None:
        reasons.append("no order number on the form")
    elif order is None:
        reasons.append(f"we have no order {record['order_id']}")
    stated, added = record["stated_total"], record["calculated_total"]
    if stated is not None and added is not None and stated != added:
        reasons.append(f"the total says ${stated:.2f}, the items add up to ${added:.2f}")
    if order and stated is not None and stated > order["total"]:
        reasons.append(f"${stated:.2f} is more than the order cost (${order['total']:.2f})")
    if record["reason_code"] == "unclear":
        reasons.append("the reason is unclear")
    if record["conflict_detected"]:
        reasons.append("two parts of the form disagree")
    return reasons
