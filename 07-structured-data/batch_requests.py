"""Maple's nightly pile as one Message Batch: build the requests and check them. SENDING NEEDS AN API KEY: we don't send.

Usage: uv run batch_requests.py     (writes results/batch_requests.json)
"""
import json
import re
from pathlib import Path

from return_form import EXAMPLES, HONEST_TOOL, PROMPT, QUESTION_TOOL, RULES


def build() -> list[dict]:
    tools = [{**t, "strict": True} for t in (HONEST_TOOL, QUESTION_TOOL)]
    return [{"custom_id": path.stem,                                  # our name for this request: results come back in any order
             "params": {"model": "claude-haiku-5-5", "max_tokens": 2048, "system": PROMPT + RULES + EXAMPLES,
                        "tools": tools, "tool_choice": {"type": "any"},       # must call a tool, and may choose which one
                        "messages": [{"role": "user", "content": f"<form>\n{path.read_text()}</form>"}]}}
            for path in sorted(Path("forms").glob("*.txt"))]


def send_again(results: list[dict], requests: list[dict]) -> list[dict]:
    """Only the requests that failed, found by custom_id. Never the whole batch."""
    failed = {r["custom_id"] for r in results if r["result"]["type"] in ("errored", "expired")}
    return [r for r in requests if r["custom_id"] in failed]


def nullable(schema) -> int:
    """How many fields use a type list like ["string", "null"]. Strict tools allow 16 in one request."""
    if isinstance(schema, dict):
        return isinstance(schema.get("type"), list) + sum(nullable(v) for v in schema.values())
    return sum(nullable(v) for v in schema) if isinstance(schema, list) else 0


if __name__ == "__main__":
    requests = build()
    assert all(re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", r["custom_id"]) for r in requests)
    ended = [{"custom_id": "slip-2", "result": {"type": "expired"}}, {"custom_id": "note-1", "result": {"type": "succeeded"}}]
    assert [r["custom_id"] for r in send_again(ended, requests)] == ["slip-2"]      # our own test data, not a real batch
    Path("results/batch_requests.json").write_text(json.dumps(requests, indent=1))
    print(f"{len(requests)} requests: {', '.join(r['custom_id'] for r in requests)}")
    print(f"Nullable fields in the strict tools: {sum(nullable(t['input_schema']) for t in requests[0]['params']['tools'])} of 16 allowed")
    print("Saved: results/batch_requests.json. NOT SENT: the Message Batches API needs an API key.\n")
    print("Maple promises an answer within 30 hours. A batch may take up to 24 hours.")
    for every in (4, 6, 8):
        worst = every + 24
        print(f"  send a batch every {every} hours: worst case {worst} hours, {'too late' if worst > 30 else f'{30 - worst} hours to spare'}")
