"""Our own extraction rules, tested with no AI (the team's testing rule: PASS or FAIL per line, exit code 1 on a failure)."""
import sys

from validate_return import fixable, for_a_person

FORM = "Order A1003. The seam was torn. 2 x Socks $12.00 each. Total $24.00"
GOOD = {"order_id": "A1003", "items": [{"name": "Socks", "quantity": 2, "unit_price": 12}], "reason_code": "damaged",
        "reason_detail": None, "reason_quote": "The seam was torn", "condition": "damaged", "purchased_on": None,
        "refund_to": None, "stated_total": 24, "calculated_total": 24, "conflict_detected": False}

CHECKS = [
    ("a good record: nothing to fix, nobody to ask", fixable(GOOD, FORM) == [] and for_a_person(GOOD) == []),
    ("order number 1003: Claude can fix it", len(fixable({**GOOD, "order_id": "1003"}, FORM)) == 1),
    ("date 09/14/2026: Claude can fix it", len(fixable({**GOOD, "purchased_on": "09/14/2026"}, FORM)) == 1),
    ("a quote that isn't on the form: Claude can fix it", len(fixable({**GOOD, "reason_quote": "it tore"}, FORM)) == 1),
    ("a wrong sum: Claude can fix it", len(fixable({**GOOD, "calculated_total": 12}, FORM)) == 1),
    ("no order number: no retry, a person", fixable({**GOOD, "order_id": None}, FORM) == [] and for_a_person({**GOOD, "order_id": None}) != []),
    ("the customer's total is wrong: no retry, a person", fixable({**GOOD, "stated_total": 30}, FORM) == [] and for_a_person({**GOOD, "stated_total": 30}) != []),
]

for what, ok in CHECKS:
    print("PASS" if ok else "FAIL", "", what)
sys.exit(not all(ok for _, ok in CHECKS))
