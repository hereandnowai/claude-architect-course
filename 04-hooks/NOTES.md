# Notes: Claude Certified Architect course, Episode 4 of 10 (rules the agent can't break)

Notes: versions, exact paths and tree, decisions, sources. All runs: `output.txt`.

## Versions used (28 Nov 2026)
| Tool | Version |
|---|---|
| macOS / machine | 26.7.3, Apple M4 Max, 128 GB |
| uv / Python | 0.11.12 / CPython 3.12.12 |
| anthropic / claude-agent-sdk / mcp | 2.14.0 / 0.2.189 / 2.3.0 (unchanged since episode 3) |
| Claude Code (installed) | 2.1.332, Claude Max plan login, no ANTHROPIC_API_KEY |
| Ollama / model | 0.32.13 / `qwen3.5:4b` (Part 2 only) |
| Model used by Claude Code and the SDK | `claude-opus-5-5` (plan default, from the init message) |

Nothing new to install: hooks are part of the Agent SDK (`HookMatcher`) and of Claude Code (settings files).

## Exact steps and paths (what the viewer sees)
```
~/Desktop/claude-architect-course/          ← File → Open Folder (the same folder as episodes 1–3)
├── .claude/
│   └── settings.json   ← step 13 (NEW: PreToolUse command hook, matcher mcp__maple__issue_refund)
├── .venv/ .gitignore(+handoffs.jsonl) .mcp.json .python-version README.md main.py pyproject.toml uv.lock
├── agent_hooks.py   ← step 6 (NEW: copy of agent_mcp.py + hooks={PreToolUse: refund_limit})
│                      step 8 (EDITED: + verified_first, PostToolUse remember_customer)
│                      step 10 (EDITED: + PostToolUse clean_shipment)
│                      step 11 (EDITED: ESCALATE rules + examples added to the system prompt)
├── guards.py        ← step 5 (NEW: REFUND_LIMIT, deny(), refund_limit) · step 8 (EDITED: verified, read_result,
│                      remember_customer, verified_first) · step 10 (EDITED: NORTHPOST_STATUS, clean_shipment)
│                      step 11 (EDITED: refund_limit's reason now says "Call hand_to_human with a summary")
├── maple_data.py    ← step 3 (EDITED: Lucas C-105, order A1005 touring kayak $420 delivered, parcel PP-6342)
│                      step 10 (EDITED: order A1006 camping stove $59, NorthPost parcel NP-7730 {status 2, eta 1797854400})
├── maple_server.py  ← step 10 (EDITED: get_shipment accepts PP- or NP- numbers)
│                      step 11 (EDITED: fifth tool hand_to_human, writes handoffs.jsonl)
├── prompt_rule_test.py ← step 4 (NEW: the prompt rule, 10 runs on the free local model)
├── refund_guard.py  ← step 13 (NEW: the Claude Code hook script; imports REFUND_LIMIT from guards.py)
├── agent_mcp.py mcp_check.py maple_tools.py loop_by_hand.py agent_sdk.py tool_test.py lazy_tools.py extra_tools.py
│   tool_choice_demo.py policy_helper.py                          (from episodes 1–3, unchanged)
├── handoffs.jsonl   (made by hand_to_human at run time; git-ignored, not in the repo)
└── policies/        (episode 2)
```
Commands, in order: (File → Open Folder) → `export MAPLE_API_KEY=maple-demo-key` → `uv run mcp_check.py` → (maple_data.py)
(prompt_rule_test.py) `uv run prompt_rule_test.py` → (guards.py) (agent_hooks.py) `uv run agent_hooks.py "I'm Lucas, … 420 dollars."` →
(edit guards.py, agent_hooks.py) `uv run agent_hooks.py "I'm Olivia. Order A1003 arrived torn. Please refund the 89 dollars."` →
`… "I'm Olivia, olivia@example.com. …"` → (edit maple_data.py, maple_server.py, guards.py, agent_hooks.py)
`uv run agent_hooks.py "Where is my parcel NP-7730?"` → (edit maple_server.py, guards.py, agent_hooks.py)
`uv run agent_hooks.py "I'm Lucas, … 420 dollars."` → `uv run agent_hooks.py "I'm Liam, … real person about order A1002."` →
`cat handoffs.jsonl` → (refund_guard.py, .claude/settings.json) `echo '{…420…}' | uv run refund_guard.py` → `echo '{…89…}' | …` →
`claude -p "I'm Lucas, … 420 dollars." --allowedTools "mcp__maple__*"`

This repo folder holds the project as it is at the END of episode 4. Line counts: guards.py 65, agent_hooks.py 62,
refund_guard.py 16, prompt_rule_test.py 35, maple_server.py 103, .claude/settings.json 12.

## Decisions and findings
1. **The core decision (from the exam guide, 1.4/1.5):** prompt instructions are probabilistic, hooks are deterministic.
   Shown for real: the rule in the prompt was broken by the small local model in 6 of 10 runs (Lucas, $420), and 3 of 10 in
   an earlier test (Emma's $249 tent). Claude isn't tested 10 times (plan usage) and we say so: Claude follows rules much
   better, but "much better" isn't "always".
2. **Why Lucas:** the first SDK try used Emma's $249 tent (order A1001). Claude saw the parcel was still at the depot and
   asked her to confirm, so it never tried a refund (output.txt). A delivered, expensive order was needed: Lucas's $420
   kayak (new customer C-105, order A1005). International name, as the owner asked.
3. **Limit $150:** our own number (the guide's examples use other amounts; we don't copy them). Olivia's $89 is under it,
   Lucas's $420 is over it.
4. **What Claude sees on a deny (Agent SDK and Claude Code):** the tool result is an error:
   `PreToolUse:mcp__maple__issue_refund hook error: <our reason>`. Claude then explains it to the customer.
5. **`allowed_tools` vs hooks:** `mcp__maple__*` pre-approves Maple's tools, yet the PreToolUse deny still stops the call
   (docs: deny beats allow; the most restrictive result applies).
6. **Two PreToolUse hooks on one matcher** (refund_limit, verified_first) run in parallel; either deny blocks (docs:
   "When multiple PreToolUse hooks return different decisions, deny takes priority over defer, which takes priority over
   ask, which takes priority over allow").
7. **The verification gate self-corrected:** with Olivia's email in the message, Claude first tried the refund, got the
   verified_first deny, called find_customer, and the second refund went through (R-1). Without the email, Claude asked for it.
8. **`verified` is one dict per process** (one chat per run in our scripts). A real server keeps it per session
   (`input_data["session_id"]`). The lesson says "in this chat".
9. **"Verified" here means find_customer confirmed the email and the order is in that customer's list.** Real identity
   checks are stronger (a code sent to the email, a login); the pattern is the same: a prerequisite the code checks.
10. **tool_response shape for MCP tools in PostToolUse:** a list of content blocks, `[{"type": "text", "text": "{json}"}]`
    (logged in a debug run, not shown). `updatedToolOutput` in the same shape replaces what Claude sees; the SDK's
    ToolResultBlock then shows the cleaned text. `updatedMCPToolOutput` is the older MCP-only field (docs).
11. **NorthPost status:** first run used status 4 "Out for delivery" with arrival Monday, which reads oddly; changed to
    status 2 "In transit". The Unix time 1797854400 is a Monday at 12:00 UTC; the hook turns it into the weekday only, so
    no date appears on screen (timeless rule).
12. **hand_to_human's inputs are the summary** (guide 1.4: customer ID, root cause, refund amount, recommended action; we
    add the order, what the customer wants, what was already done). The description says the human can't see the chat.
    The Liam run: no lookups, immediate handoff, `customer_id` "Unknown (email: …)" (Claude didn't look him up, as the rule
    says: "Don't look things up first").
13. **Escalation rules live in the prompt, not a hook:** "when to hand over" is a judgment call (guide 5.2: explicit
    criteria with few-shot examples in the system prompt). The money rule is a hook. That contrast is the episode's decision.
14. **Claude Code command hook:** JSON on stdin; we print the deny JSON on stdout and exit 0 (same JSON shape as the SDK
    callback). The alternative, `exit 2` with the reason on stderr, is mentioned. `"$CLAUDE_PROJECT_DIR"` makes the path
    work from any folder. The script imports REFUND_LIMIT from guards.py (one rule, one number).
15. **Claude Code run done in a fresh copy outside the main project folder**, so no parent CLAUDE.md from our own machine is
    loaded (the viewer's Desktop folder has none either). `claude mcp list`/init list our own connectors: never shown.
16. **The Agent SDK ignores `.claude/settings.json` here** because `setting_sources=[]`; with `setting_sources=["project"]`
    it would also run the command hook (docs: shell command hooks from settings files run when the setting source is enabled).
17. **Plan usage:** 8 runs on the plan (7 Agent SDK, 1 claude -p) + 1 debug run (shape of tool_response) = 9, all short.
    The 20 local-model runs are free.

## Exam guide vs the product
- The guide (task statement 1.5) speaks of "Agent SDK hooks" and PostToolUse normalization without naming fields; the docs
  name them: `permissionDecision: "deny"` + `permissionDecisionReason` (PreToolUse), `updatedToolOutput` (PostToolUse; the
  older `updatedMCPToolOutput` works for MCP tools only).
- The Python Agent SDK has fewer hook events than TypeScript/Claude Code (e.g. SessionStart/SessionEnd are TypeScript-only in
  the SDK table); PreToolUse, PostToolUse, PostToolUseFailure, UserPromptSubmit, Stop, SubagentStart/Stop, PreCompact,
  PermissionRequest and Notification are in both.
- The guide's tool names (process_refund, get_customer, lookup_order) differ from Maple's (issue_refund, find_customer,
  get_order): same pattern.

## Windows
Not run on Windows. `uv run …` is the same; set the variable with `$env:MAPLE_API_KEY="maple-demo-key"` (PowerShell). The
`echo '{…}' | uv run refund_guard.py` test: in PowerShell use `'{…}' | uv run refund_guard.py`.

## Sources (official docs pages)
- Agent SDK hooks (events table, HookMatcher, deny example, outputs, updatedToolOutput, priority, parallel hooks):
  https://code.claude.com/docs/en/agent-sdk/hooks
- Claude Code hooks reference (events, exit code 2, JSON deny, matcher rules, $CLAUDE_PROJECT_DIR): https://code.claude.com/docs/en/hooks
- Claude Code settings (project .claude/settings.json is shared): https://code.claude.com/docs/en/settings
- Use the Claude Agent SDK with your Claude plan: https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
- Exam guide v1.1 (task statements 1.4, 1.5, 5.2): PDF from the Anthropic Partner Academy (read 26 Nov 2026; not on disk this session).
