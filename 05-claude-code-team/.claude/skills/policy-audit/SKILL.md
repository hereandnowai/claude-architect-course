---
name: policy-audit
description: Compare one of Maple's policy files with the Python code that enforces it, and list every mismatch. Use after a policy or a limit changes.
argument-hint: "[policy name, like refunds]"
context: fork
agent: Explore
allowed-tools: Read Grep Glob
---
Audit Maple & Co.'s "$ARGUMENTS" policy. You can't see the main conversation, so everything you need is here.

1. Read policies/$ARGUMENTS.md. Note every rule with a number, a limit or a condition.
2. Search the Python files for the code that enforces each rule: constants, if-checks, error messages, hook reasons.
3. Also look for limits in the code that the policy file doesn't mention.

Reply with only a short table, at most 8 rows: rule | where in the code (file:line) | match? (yes / NO / not in policy).
Then one line: the most important fix, or "All rules match."
