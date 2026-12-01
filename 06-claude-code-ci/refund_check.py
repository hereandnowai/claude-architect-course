"""Three concrete examples of how a refund must work, written BEFORE the fix. No model, no AI. Run: uv run refund_check.py"""
import json
import os

os.environ.setdefault("MAPLE_API_KEY", "maple-demo-key")   # the made-up demo key, so the server may refund
import maple_data as shop                                   # noqa: E402
import maple_server as server                               # noqa: E402  (imported after the key is set)


def through_shop(**call):      # the path our own agents use (run_tool)
    answer = shop.issue_refund(**call)
    return {"isError": "error" in answer, **answer}


def through_server(**call):    # the path every MCP client uses
    result = server.issue_refund(**call)
    return {"isError": bool(result.is_error), **json.loads(result.content[0].text)}


# Olivia's order A1003 cost $89.00. (what we check, which path, the call, what must come back)
EXAMPLES = [
    ("gift card, $50.00 of $89.00: 10% extra", through_shop,
     dict(order_id="A1003", amount=50, reason_code="changed_mind", reason="changed mind", to_gift_card=True),
     {"isError": False, "amount": 55.0}),
    ("gift card, $120.00 of $89.00: refused", through_shop,
     dict(order_id="A1003", amount=120, reason_code="changed_mind", reason="changed mind", to_gift_card=True),
     {"isError": True}),
    ("server, $89.00 back to the card", through_server,
     dict(order_id="A1003", amount=89, reason_code="damaged", reason="arrived torn"),
     {"isError": False, "amount": 89.0}),
]

failed = 0
for name, how, call, want in EXAMPLES:
    try:
        got = how(**call)
    except Exception as error:                              # a crash is a failure too
        got = {"crash": f"{type(error).__name__}: {error}"}
    ok = all(got.get(k) == v for k, v in want.items())
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"\n      want {want}\n      got  {got}"))
print(f"\n{len(EXAMPLES) - failed} of {len(EXAMPLES)} examples pass")
raise SystemExit(1 if failed else 0)
