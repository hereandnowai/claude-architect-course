"""Maple's CI review: Claude Code reviews a pull request, with nobody at the keyboard (claude -p).

Pass 1: each changed file on its own (problems inside it). Pass 2: all files together (problems between files).
Every answer must match review/findings.schema.json. A sure, high-severity finding fails the check (exit code 1).
No valid answer also fails it: a broken review never passes.
Usage: uv run ci_review.py [base branch, default main]
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

BASE = sys.argv[1] if len(sys.argv) > 1 else "main"
SCHEMA = Path("review/findings.schema.json").read_text()
LAST = Path("review/last-findings.json")      # the findings of the last run, with their ids
RULES = "Follow the code review rules in CLAUDE.md."


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def claude(prompt: str, diff: str, tools: str = "") -> list[dict]:
    """One non-interactive Claude Code run. Its answer must match our JSON schema."""
    command = [shutil.which("claude") or "claude", "-p", prompt,
               "--output-format", "json", "--json-schema", SCHEMA,    # machine-readable findings
               "--tools", tools,                                        # read-only tools, or none at all
               "--setting-sources", "project", "--strict-mcp-config"]   # only this repository's settings
    run = subprocess.run(command, input=diff, capture_output=True, text=True)
    if run.returncode != 0:                                  # no valid answer: stop, and the check fails (exit code 1)
        sys.exit(f"REVIEW STOPPED: claude ended with exit code {run.returncode}.")
    try:
        answer = json.loads(run.stdout)
    except ValueError:
        sys.exit("REVIEW STOPPED: the answer is not JSON.")
    if answer.get("is_error"):
        sys.exit("REVIEW STOPPED: Claude Code reported an error.")
    if not answer.get("structured_output"):
        sys.exit("REVIEW STOPPED: the answer has no structured_output.")
    return answer["structured_output"]["findings"]


def main() -> int:
    files = git("diff", "--name-only", f"{BASE}...HEAD").split()
    earlier = json.loads(LAST.read_text()) if LAST.exists() else []
    note = ""
    if earlier:                                       # a re-run: only new or still-open problems
        note = (" Earlier findings on this pull request, with their ids: " + json.dumps(earlier) +
                " Report only problems that are new or still not fixed. If one is still there, put its id in"
                " 'earlier'. Never report one that has been fixed.")

    findings = []
    for name in files:                                # pass 1: one file at a time, no tools
        print(f"pass 1 · {name}")
        diff = git("diff", f"{BASE}...HEAD", "--", name)
        found = claude(f"Review only this file's changes, for problems inside this file. {RULES}{note}", diff)
        findings += [dict(f, review="per-file") for f in found]
    print("pass 2 · all files together")             # pass 2: across files, read-only tools
    found = claude("Review how the changed files work together: a name, a field or a rule that changes in one file"
                   f" and is used in another. Read the files you need. Skip problems inside one file. {RULES}{note}",
                   git("diff", f"{BASE}...HEAD"), tools="Read,Grep,Glob")
    findings += [dict(f, review="cross-file") for f in found]

    seen, unique = set(), []                          # both passes may report the same line: keep it once
    for f in findings:
        if (f["file"], f["line"]) not in seen:
            seen.add((f["file"], f["line"]))
            unique.append(f)
    findings = unique
    known, used = {e["id"] for e in earlier}, set()
    number = max([int(e["id"][1:]) for e in earlier], default=0)
    for f in findings:                                # a repeat keeps its id; a new finding gets the next one
        if f.get("earlier") in known - used:
            f["id"] = f["earlier"]
        else:
            number += 1
            f["id"] = f"F{number}"
        used.add(f["id"])

    sure = [f for f in findings if f["confidence"] >= 0.8]     # become comments on the pull request
    check = [f for f in findings if f["confidence"] < 0.8]     # a person looks at these first
    print(f"\n{len(sure)} comment(s) for the pull request:")
    for f in sure:
        still = " · still open" if f["id"] in known else ""
        print(f"  {f['id']} {f['file']}:{f['line']}  [{f['category']} · {f['severity']} · {f['review']}{still}]  {f['issue']}")
    if check:
        print(f"{len(check)} finding(s) for a person to check first (confidence below 0.8)")
    if earlier:
        fixed = [e["id"] for e in earlier if e["id"] not in {f["id"] for f in findings}]
        print(f"fixed since the last run: {', '.join(fixed) or 'none'}")

    Path("review/comments.json").write_text(json.dumps(        # the shape of GitHub's inline review comments
        [{"path": f["file"], "line": f["line"], "body": f"**{f['category']} · {f['severity']}**: {f['issue']}"
          f"\n\nFix: {f['fix']}"} for f in sure], indent=2))
    LAST.write_text(json.dumps([{k: f[k] for k in ("id", "file", "line", "category", "issue")} for f in findings], indent=2))

    high = [f for f in sure if f["severity"] == "high"]      # only findings Claude is sure of can block
    print("CHECK FAILED: fix the high-severity findings first." if high else "CHECK PASSED")
    return 1 if high else 0


if __name__ == "__main__":
    sys.exit(main())
