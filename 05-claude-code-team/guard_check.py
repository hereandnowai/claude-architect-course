"""A tiny test for refund_guard.py: we play Claude Code and send it refund calls on stdin. No model, no AI: just the hook."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
GUARD = ["uv", "run", str(HERE / "refund_guard.py")]  # the same command as .claude/settings.json

CHECKS = [
    # (order_id, amount, reason code, should it be denied?)
    ("A1002", 420.00, "damaged", True),    # over the limit: a human must decide
    ("A1001", 89.00, "damaged", False),    # under the limit, a known code: the hook stays quiet
    ("A1001", 89.00, "changed_mind", False),  # another known code
    ("A1001", 89.00, "because", True),     # not one of Maple's reason codes
    ("A1001", 89.00, None, True),          # no reason code at all
]


def hook_input(order_id: str, amount: float, reason_code: str | None) -> dict:
    """The JSON Claude Code sends to a PreToolUse hook."""
    tool_input = {"order_id": order_id, "amount": amount, "reason": "arrived damaged"}
    if reason_code is not None:
        tool_input["reason_code"] = reason_code
    return {
        "session_id": "guard-check",
        "transcript_path": "/dev/null",
        "cwd": str(HERE),
        "permission_mode": "default",
        "hook_event_name": "PreToolUse",
        "tool_name": "mcp__maple__issue_refund",
        "tool_input": tool_input,
    }


def run_guard(payload: dict) -> tuple[int, str]:
    result = subprocess.run(GUARD, input=json.dumps(payload), capture_output=True, text=True, cwd=HERE)
    return result.returncode, result.stdout.strip()


def main() -> int:
    failures = 0
    for order_id, amount, reason_code, want_deny in CHECKS:
        code, out = run_guard(hook_input(order_id, amount, reason_code))
        decision = json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else None
        denied = decision == "deny"
        ok = code == 0 and denied == want_deny
        failures += not ok
        expected = "denied" if want_deny else "allowed"
        print(f"{'PASS' if ok else 'FAIL'}  ${amount:.2f} refund on {order_id}, reason code {reason_code!r}, "
              f"is {expected}"
              + ("" if ok else f"  (exit {code}, stdout {out!r})"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
