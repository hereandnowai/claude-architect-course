"""The refund rules as a Claude Code hook. Claude Code sends the tool call as JSON on stdin; we answer on stdout."""
import json
import sys

from guards import REFUND_LIMIT, reason_code_problem  # one rule, one definition: the same as the Agent SDK hooks


def deny(reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason,
    }}))


call = json.load(sys.stdin)  # {"tool_name": "mcp__maple__issue_refund", "tool_input": {...}, ...}
amount = float(call["tool_input"].get("amount", 0))
problem = reason_code_problem(call["tool_input"])
if amount > REFUND_LIMIT:
    deny(f"Refunds over ${REFUND_LIMIT:.0f} need a human. No money was moved. "
         "Call hand_to_human with a summary and the reason code.")
elif problem:
    deny(problem)
sys.exit(0)  # printed nothing? Then we have no opinion, and the call goes ahead
