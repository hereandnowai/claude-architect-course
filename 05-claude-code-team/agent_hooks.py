"""Maple's agent with rules it can't break: hooks run our own code around Claude's tool calls. On your Claude plan."""
import os
import sys

import anyio
from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, HookMatcher, ResultMessage, TextBlock,
                              ToolResultBlock, ToolUseBlock, UserMessage, query)

from guards import clean_shipment, reason_code_known, refund_limit, remember_customer, verified_first
from maple_data import SYSTEM_PROMPT

MAPLE_SERVER = {"command": "uv", "args": ["run", "maple_server.py"],
                "env": {"MAPLE_API_KEY": os.environ.get("MAPLE_API_KEY", "")}}
REFUND = "mcp__maple__issue_refund"
ESCALATE = """
When to hand the chat to a human (call hand_to_human):
1. The customer asks for a human. Do it at once. Don't look things up first.
2. A rule blocks you, or Maple's policy doesn't cover the request.
3. You can't make progress.
Being upset is not a reason on its own: say sorry and offer to fix it. Hand over if they ask again.
If a lookup finds more than one match, ask for one more detail. Never pick one yourself.
Examples:
"Get me a real person." -> call hand_to_human now.
"This is the third time I ask! Where is my parcel?" -> say sorry, track it, answer.
"Can you match a competitor's lower price?" -> the policy doesn't say: call hand_to_human.
"""

options = ClaudeAgentOptions(
    system_prompt=SYSTEM_PROMPT + ESCALATE,  # when to hand over: rules + examples
    mcp_servers={"maple": MAPLE_SERVER},
    tools=[],                             # no built-in tools: only Maple's
    allowed_tools=["mcp__maple__*"],      # may run without asking...
    hooks={
        "PreToolUse": [HookMatcher(matcher=REFUND, hooks=[refund_limit, verified_first, reason_code_known],   # ...but our hooks check every refund
                                   on_failure="block")],   # and if a hook crashes, the refund is blocked too
        "PostToolUse": [HookMatcher(matcher="mcp__maple__find_customer", hooks=[remember_customer]),
                        HookMatcher(matcher="mcp__maple__get_shipment", hooks=[clean_shipment])],
    },
    setting_sources=[],                   # ignore settings files: this agent's hooks are here, in code
    max_turns=10,                         # a safety net
)


async def main(question: str) -> None:
    async for message in query(prompt=question, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, ToolUseBlock):
                    print(f"Claude asks for a tool: {block.name} {block.input}")
                elif isinstance(block, TextBlock):
                    print(f"Claude: {block.text}")
        elif isinstance(message, UserMessage) and isinstance(message.content, list):
            for block in message.content:
                if isinstance(block, ToolResultBlock):
                    error = " (isError)" if block.is_error else ""
                    print(f"Tool result{error}: {block.content}")
        elif isinstance(message, ResultMessage):
            print(f"Done: {message.subtype}, {message.num_turns} turns, {message.duration_ms / 1000:.1f} s")


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "Where is my order A1001?"
    anyio.run(main, question)
