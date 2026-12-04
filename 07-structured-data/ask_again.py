"""Can a retry find what isn't on the form? Theo's note has no order number. We ask again anyway. (Needs your Claude plan.)"""
import json
from pathlib import Path

import anyio

from extract import extract


async def main() -> None:
    form = Path("forms/note-3.txt").read_text()
    record = next(r for r in json.loads(Path("results/honest.json").read_text()) if r["form"] == "note-3")["record"]
    print("First record:  order_id =", record["order_id"])
    again = await extract(f"<form>\n{form}</form>\n\nYour last record failed our checks:\n{json.dumps(record)}\n\nErrors:\n"
                          "- order_id is missing: every return needs an order number.\n\n"
                          "Look at the form again and record it once more.", "honest")
    print("After a retry: order_id =", again["record"]["order_id"] if again["record"] else f"(no record) {again['text'][:160]}")


if __name__ == "__main__":
    anyio.run(main)
