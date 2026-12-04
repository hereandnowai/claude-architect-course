---
description: Run Maple's checks that need no AI, and report PASS or FAIL for each one.
allowed-tools: Bash(uv run mcp_check.py) Bash(uv run guard_check.py)
---
Run Maple's no-AI checks. Run each command exactly as written, on its own:

1. `uv run mcp_check.py`
2. `uv run guard_check.py`

Don't change any file. Reply with one line per check: PASS or FAIL, the file, and a few words on what failed.
