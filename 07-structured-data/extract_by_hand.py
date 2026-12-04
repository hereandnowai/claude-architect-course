"""Extraction with the raw message loop, as in episode 1: the tool is never run. Its input IS the data. (Ollama, free, local)"""
import json
from pathlib import Path

import anthropic

from return_form import NAIVE_PROMPT, NAIVE_TOOL

client = anthropic.Anthropic(base_url="http://localhost:11434", api_key="ollama")

response = client.messages.create(
    model="qwen3.5:4b", max_tokens=1024, system=NAIVE_PROMPT, tools=[NAIVE_TOOL],
    messages=[{"role": "user", "content": Path("forms/email-1.txt").read_text()}],
    thinking={"type": "disabled"},  # Ollama only: faster on a laptop
)
print("stop_reason:", response.stop_reason)
for block in response.content:
    if block.type == "tool_use":
        print(block.name, json.dumps(block.input, indent=2))
