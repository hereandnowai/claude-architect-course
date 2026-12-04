"""What we ask Claude to fill in: two extraction tools, the naive schema and the honest one, and the prompts."""

NAME = {"type": "string"}


def returns_tool(properties: dict) -> dict:
    return {"name": "record_return",
            "description": "Record one customer's return form. Use it when the customer wants to send something back or wants money back.",
            "input_schema": {"type": "object", "properties": properties, "required": list(properties),
                             "additionalProperties": False}}


QUESTION_TOOL = {                                    # the second extraction tool: not every document is a return
    "name": "record_question",
    "description": "Record a customer's question. Use it when the customer isn't sending anything back.",
    "input_schema": {"type": "object",
                     "properties": {"order_id": {"type": ["string", "null"]}, "question": {"type": "string"}},
                     "required": ["order_id", "question"], "additionalProperties": False},
}

# Version 1, the naive schema: every field is required, and nothing may be empty
NAIVE_TOOL = returns_tool({
    "order_id": {"type": "string", "description": "The order number, like A1001"},
    "items": {"type": "array", "items": {"type": "object", "properties": {"name": NAME, "quantity": {"type": "integer"}},
              "required": ["name", "quantity"], "additionalProperties": False}},
    "reason_code": {"type": "string", "enum": ["damaged", "late", "wrong_item", "changed_mind"]},
    "condition": {"type": "string", "enum": ["unused", "used", "damaged"]},
    "purchased_on": {"type": "string", "description": "The date of purchase, YYYY-MM-DD"},
    "refund_to": {"type": "string", "enum": ["original_payment", "gift_card"]},
    "stated_total": {"type": "number", "description": "The refund total in US dollars"},
})

# Version 2, the honest schema: a field may be null, unclear or other
SURE = {"type": "number", "description": "How sure you are of this field, from 0 to 1"}
HONEST_TOOL = returns_tool({
    "order_id": {"type": ["string", "null"], "description": "The order number on the form; null if there is none"},
    "items": {"type": "array", "items": {"type": "object", "properties": {
        "name": NAME, "quantity": {"type": "integer"},
        "unit_price": {"type": ["number", "null"], "description": "The price of one, if the form says it"}},
        "required": ["name", "quantity", "unit_price"], "additionalProperties": False}},
    "reason_code": {"type": "string", "enum": ["damaged", "late", "wrong_item", "changed_mind", "other", "unclear"],
                    "description": "other: a clear reason that isn't in the list; unclear: no reason, or two that disagree"},
    "reason_detail": {"type": ["string", "null"], "description": "Only for other: the reason in a few words"},
    "reason_quote": {"type": ["string", "null"], "description": "The exact words on the form that show the reason"},
    "condition": {"type": "string", "enum": ["unused", "used", "damaged", "unclear"]},
    "purchased_on": {"type": ["string", "null"], "description": "The date of purchase; null if the form doesn't say it"},
    "refund_to": {"type": ["string", "null"], "enum": ["original_payment", "gift_card", None]},
    "stated_total": {"type": ["number", "null"], "description": "The total the customer wrote, in US dollars"},
    "calculated_total": {"type": ["number", "null"], "description": "Quantity times unit price, added up; null if a price is missing"},
    "conflict_detected": {"type": "boolean", "description": "true if two parts of the form disagree"},
    "confidence": {"type": "object", "properties": {f: SURE for f in (
        "order_id", "reason_code", "condition", "purchased_on", "refund_to", "stated_total")},
        "required": ["order_id", "reason_code", "condition", "purchased_on", "refund_to", "stated_total"],
        "additionalProperties": False},
})

NAIVE_PROMPT = "You turn Maple & Co.'s return forms into data. Read the form and call record_return, exactly once. Then reply only: done."

PROMPT = ("You turn Maple & Co.'s return forms into data. Read the form and call exactly one tool, exactly once: "
          "record_return or record_question. Then reply only: done.")

RULES = """
Write every value the same way:
- order numbers: the letter A and four digits, like A1001
- dates: YYYY-MM-DD (our forms write month/day/year); amounts: a number in US dollars
- a value the form doesn't give is null, or unclear. Never guess one.
"""

EXAMPLES = """
<examples>
<example>
<form>[handwritten note] Order a 1099. Backpack's straps are a bit too short for me, barely used it. Eighty bucks, pls.</form>
<record>order_id A1099, reason_code changed_mind, condition used, stated_total 80, purchased_on null, refund_to null</record>
<why>It's the backpack they ordered and nothing is broken, so it isn't wrong_item or damaged. Barely used is still used.
No date and no refund method on the form, so both are null.</why>
</example>
<example>
<form>RETURN SLIP (scanned) Order no.: A1098  Total: $40.00  Reason: [x] arrived late  Comment: It came on time, but the
cup is cracked.</form>
<record>reason_code unclear, conflict_detected true, condition damaged</record>
<why>The box says late, the comment says it came on time and broken. Don't pick a side: a person decides.</why>
</example>
<example>
<form>From: a customer. The tarp has a chemical smell that gives me headaches, so I'm returning it unopened.</form>
<record>reason_code other, reason_detail "smell gives them headaches", condition unused, order_id null</record>
<why>A clear reason, but none of our four: other plus a detail, not the nearest code.</why>
</example>
</examples>
"""
