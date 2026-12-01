"""InstructionsLoaded hook (only for me, in .claude/settings.local.json): log which instruction files load, and why."""
import json
import os
import sys

event = json.load(sys.stdin)                       # Claude Code sends one JSON event on stdin
here = event.get("cwd", ".")
line = f"{event['load_reason']}: {os.path.relpath(event['file_path'], here)}"
if event.get("trigger_file_path"):                 # a lazy load: which file did Claude touch?
    line += f"  <- {os.path.relpath(event['trigger_file_path'], here)}"
with open(os.path.join(here, ".claude", "instructions.log"), "a") as log:
    log.write(line + "\n")
