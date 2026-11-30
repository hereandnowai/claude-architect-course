"""The refund rule as a Claude Code hook. Claude Code sends the tool call as JSON on stdin; we answer on stdout."""
import json
import sys

from guards import REFUND_LIMIT  # one rule, one number: the same limit as the Agent SDK hook

call = json.load(sys.stdin)  # {"tool_name": "mcp__maple__issue_refund", "tool_input": {...}, ...}
amount = float(call["tool_input"].get("amount", 0))
if amount > REFUND_LIMIT:
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": f"Refunds over ${REFUND_LIMIT:.0f} need a human. No money was moved. "
                                    "Call hand_to_human with a summary.",
    }}))
sys.exit(0)  # printed nothing? Then we have no opinion, and the call goes ahead
