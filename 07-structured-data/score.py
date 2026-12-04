"""Compare extracted records with our labels, typed by a person (forms/labels.json). No AI.

Usage: uv run score.py tool | json | honest | rules | examples
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

FIELDS = ("order_id", "reason_code", "condition", "purchased_on", "refund_to", "stated_total")
LABELS = json.loads(Path("forms/labels.json").read_text())
EMPTY = (None, "unclear")                                       # "the form doesn't say"
PLACEHOLDER = ("", "unknown", "n/a", "none", "not provided", "not specified")


def values(version: str):
    """Every (form, field, value, right answer, confidence) of one run."""
    for r in json.loads(Path(f"results/{version}.json").read_text()):
        if r["tool"] in ("record_return", "json") and "not_a_return" not in LABELS[r["form"]]:
            for field in FIELDS:
                sure = r["record"].get("confidence", {}).get(field)
                yield r["form"], field, r["record"][field], LABELS[r["form"]][field], sure


def same(value, right) -> bool:
    return right in EMPTY if value in EMPTY else value == right


def main(version: str) -> None:
    rows = list(values(version))
    missing = [r for r in rows if r[3] in EMPTY]
    invented = [r for r in missing if r[2] not in EMPTY]
    print(f"{version}: {sum(same(r[2], r[3]) for r in rows)} of {len(rows)} values are right")
    print(f"The forms leave {len(missing)} values out. Filled in anyway: {len(invented)}")
    for form, field, value, right, _ in invented:
        kind = "placeholder" if str(value).strip(' "').lower() in PLACEHOLDER or value == 0 else "MADE UP"
        print(f"  {kind:<11} {form:<8} {field:<13} {value!r}")
    wrong = [r for r in rows if r not in invented and not same(r[2], r[3])]
    for form, field, value, right, _ in wrong:
        print(f"  wrong       {form:<8} {field:<13} {value!r}, the form says {right!r}")
    for title, key in (("by document type", lambda r: r[0].split("-")[0]), ("by field", lambda r: r[1])):
        groups = defaultdict(list)
        for r in rows:
            groups[key(r)].append(same(r[2], r[3]))
        print(f"{title}: " + " · ".join(f"{k} {sum(v)}/{len(v)}" for k, v in groups.items()))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "examples")
