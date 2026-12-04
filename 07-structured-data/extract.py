"""Maple's return forms become data: Claude calls an extraction tool, our code checks the record, and retries once.

Usage: uv run extract.py tool | json | honest | rules | examples     (needs your Claude plan; saves results/<version>.json)
"""
import json
import sys
from pathlib import Path

import anyio
from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, create_sdk_mcp_server,
                              query, tool)

from return_form import EXAMPLES, HONEST_TOOL, NAIVE_PROMPT, NAIVE_TOOL, PROMPT, QUESTION_TOOL, RULES
from validate_return import fixable, for_a_person

MODEL = "haiku"     # a small, fast model: a shop has hundreds of forms
VERSIONS = {"tool": ([NAIVE_TOOL], NAIVE_PROMPT),                               # one tool, every field required
            "json": ([NAIVE_TOOL], NAIVE_PROMPT.replace("call record_return, exactly once. Then reply only: done.",
                                                        "fill in the record.")),     # the same schema, as a JSON answer
            "honest": ([HONEST_TOOL, QUESTION_TOOL], PROMPT),                    # fields may be null, unclear or other
            "rules": ([HONEST_TOOL, QUESTION_TOOL], PROMPT + RULES),             # + how to write every value
            "examples": ([HONEST_TOOL, QUESTION_TOOL], PROMPT + RULES + EXAMPLES)}   # + three examples (few-shot)


async def extract(prompt: str, version: str) -> dict:
    """One request. Claude calls one extraction tool; the tool's input IS our data."""
    tools, system_prompt = VERSIONS[version]
    got = {"tool": None, "record": None, "text": ""}

    def catcher(definition):
        @tool(definition["name"], definition["description"], definition["input_schema"])
        async def catch(args):
            if got["record"] is None:
                got.update(tool=definition["name"], record=args)
            return {"content": [{"type": "text", "text": "Recorded."}]}
        return catch

    if version == "json":                            # no tool of ours: the answer itself must match the schema
        options = ClaudeAgentOptions(model=MODEL, system_prompt=system_prompt, tools=[], setting_sources=[],
                                     strict_mcp_config=True, max_turns=5,
                                     output_format={"type": "json_schema", "schema": tools[0]["input_schema"]})
        async for message in query(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                got["model"] = message.model
                got["text"] += "".join(b.text for b in message.content if isinstance(b, TextBlock))
            elif isinstance(message, ResultMessage) and message.structured_output:
                got.update(tool="json", record=message.structured_output)
        return got

    server = create_sdk_mcp_server("forms", tools=[catcher(t) for t in tools])
    options = ClaudeAgentOptions(
        model=MODEL, system_prompt=system_prompt, mcp_servers={"forms": server}, tools=[],
        allowed_tools=[f"mcp__forms__{t['name']}" for t in tools],
        setting_sources=[], strict_mcp_config=True, max_turns=5)
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            got["model"] = message.model
            got["text"] += "".join(b.text for b in message.content if isinstance(b, TextBlock))
    return got                                       # no tool call: record stays None, and a person gets the form


async def one_form(path: Path, version: str) -> dict:
    form = path.read_text()
    answer = await extract(f"<form>\n{form}</form>", version)
    result = {"form": path.stem, **answer, "errors": [], "retried": False, "person": []}
    if answer["tool"] != "record_return" or version == "tool":
        if answer["tool"] is None:
            result["person"] = ["Claude wrote: " + " ".join(answer["text"].split())[:110] + "…"]
        return result
    errors = fixable(answer["record"], form)
    if errors:                                       # the follow-up: the form, the failed record, the exact errors
        result.update(errors=errors, retried=True, first_record=answer["record"])
        again = await extract(f"<form>\n{form}</form>\n\nYour last record failed our checks:\n{json.dumps(answer['record'])}"
                              "\n\nErrors:\n- " + "\n- ".join(errors) + "\n\nLook at the form again and record it once more.",
                              version)
        if again["tool"] == "record_return":         # otherwise we keep the first record, and its errors go to a person
            result["record"] = again["record"]
    result["person"] = fixable(result["record"], form) + for_a_person(result["record"])
    return result


async def main(version: str) -> None:
    results, slots = {}, anyio.CapacityLimiter(3)    # three forms at a time

    async def work(path: Path) -> None:
        async with slots:
            results[path.stem] = await one_form(path, version)

    async with anyio.create_task_group() as tasks:
        for path in sorted(Path("forms").glob("*.txt")):
            tasks.start_soon(work, path)
    for name in sorted(results):
        r = results[name]
        note = "retry: " + " ".join(r["errors"]) if r["retried"] else "first try"
        print(f"{name:<8} {r['tool'] or '(no tool call)':<15} {note}" + (f"\n{'':9}for a person: {'; '.join(r['person'])}" if r["person"] else ""))
    Path("results").mkdir(exist_ok=True)
    Path(f"results/{version}.json").write_text(json.dumps([results[n] for n in sorted(results)], indent=1))
    print(f"\n{len(results)} documents, {sum(r['retried'] for r in results.values())} retried, "
          f"{sum(bool(r['person']) for r in results.values())} for a person. Model: {', '.join({r['model'] for r in results.values()})}."
          f" Saved: results/{version}.json")


if __name__ == "__main__":
    anyio.run(main, sys.argv[1] if len(sys.argv) > 1 else "examples")
