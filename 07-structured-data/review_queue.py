"""Who checks what: calibrate a confidence threshold on labeled forms, then route each return. No AI.

Usage: uv run review_queue.py [honest | rules | examples]
"""
import json
import random
import sys
from pathlib import Path

from score import FIELDS, same, values

THRESHOLD = 0.8                          # chosen from the table below, never guessed


def calibrate(version: str) -> None:
    rows = list(values(version))
    print("Threshold  values at or above it  wrong ones among them")
    for threshold in (0.0, 0.5, 0.7, 0.8, 0.9, 0.95):
        kept = [r for r in rows if r[4] >= threshold]
        print(f"  {threshold:<8.2f} {len(kept):>10} of {len(rows)} {sum(not same(r[2], r[3]) for r in kept):>16}")


def route(version: str) -> tuple[list, list]:
    automatic, queue = [], []
    for r in json.loads(Path(f"results/{version}.json").read_text()):
        if r["tool"] != "record_return":
            continue                     # a question goes to the support agent
        sure = r["record"]["confidence"]
        why = r["person"] + [f"{f} is only {sure[f]:.2f} sure" for f in FIELDS if sure[f] < THRESHOLD]
        (queue if why else automatic).append((r["form"], why))
    return automatic, sorted(queue, key=lambda q: -len(q[1]))      # the most doubtful form first


def audit(automatic: list, each: int = 1) -> list[str]:
    """A stratified random sample: some of every document type, even the rare ones."""
    kinds = sorted({form.split("-")[0] for form, _ in automatic})
    pick = random.Random(7)              # a fixed seed, so you get the same sample as we did
    return [f for kind in kinds for f in sorted(pick.sample(
        [f for f, _ in automatic if f.startswith(kind)], each))]


if __name__ == "__main__":
    version = sys.argv[1] if len(sys.argv) > 1 else "examples"
    calibrate(version)
    automatic, queue = route(version)
    print(f"\nThreshold {THRESHOLD}. Automatic: {len(automatic)} returns ({', '.join(f for f, _ in automatic)})")
    print(f"For a person: {len(queue)} returns")
    for form, why in queue:
        print(f"  {form:<8} {'; '.join(why)}")
    print(f"A person also checks, from the automatic ones: {', '.join(audit(automatic))}")
