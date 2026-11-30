# Claude Certified Architect – Foundations, Episode 4 of 10: Rules the Agent Can't Break

**HERE AND NOW AI** · *AI is Good*

Episode 4 of our **Claude Certified Architect – Foundations** exam-prep course on the
[HERE AND NOW AI YouTube channel](https://youtube.com/@hereandnow_ai).
We continue the project from [episode 3](../03-mcp-server/): Maple & Co.'s support agent, for a made-up outdoor-gear shop.
In episode 3, Claude was careful: it looked an order up before a refund. But careful isn't a guarantee. Today we add
**rules the agent can't break**, written in code, not in the prompt.

- **A rule in the prompt, tested:** "never refund more than $150", 10 tries on a small free model. It broke the rule in 6 of 10.
- **Hooks in the Claude Agent SDK:** our own Python functions that run **before** a tool call (`PreToolUse`: allow or deny)
  and **after** it (`PostToolUse`: remember something, or clean the result before Claude reads it).
- **A refund limit** Claude can't talk its way past, and **a gate**: no money moves until `find_customer` has verified the
  customer and the order is theirs.
- **Clean data:** a second carrier sends codes and Unix times; a hook turns them into the words Claude already knows.
- **A clean handoff to a human:** a `hand_to_human` tool with a structured summary, and clear rules for when to use it.
- **The same rule in Claude Code:** a command hook in `.claude/settings.json`.

Exam coverage: Domain 1, Agentic Architecture & Orchestration (27%), task statements **1.4** and **1.5**; Domain 5,
Context Management & Reliability (15%), task statement **5.2**.

> Independent course: not affiliated with or endorsed by Anthropic. Claude is a trademark of Anthropic, PBC.
> We never use real exam questions (candidates sign a confidentiality agreement); all practice questions are our own.

**The decision of this episode:** *is an instruction good enough, or does this need code the agent can't be talked out of?*
Money, identity and compliance: code (a hook). Judgment calls, like when a chat needs a person: the prompt, with examples.

**8 parts, 13 steps.** Tick each one as you go.

| Part | Step | |
|---|---|---|
| 1. Pick up where we left off | 1. What episodes 1–3 built · 2. Open the project, check it still runs | ☐ ☐ |
| 2. A rule in the prompt | 3. Lucas and a big refund · 4. Test the prompt rule 10 times | ☐ ☐ |
| 3. A hook that blocks big refunds | 5. guards.py: the refund limit · 6. agent_hooks.py: register the hook · 7. Watch the hook say no | ☐ ☐ ☐ |
| 4. Verify before money moves | 8. Remember the customer, then gate the refund · 9. Watch: blocked, then verified | ☐ ☐ |
| 5. Clean data before Claude reads it | 10. A second carrier, a cleaning hook | ☐ |
| 6. Hand over to a human | 11. hand_to_human + when to hand over · 12. Watch two handoffs | ☐ ☐ |
| 7. The same rule in Claude Code | 13. A command hook in .claude/settings.json | ☐ |
| 8. Exam lens + practice | 10 practice questions (in the video) | |

You need episode 1's setup (uv, VS Code, Ollama with `qwen3.5:4b`, Claude Code signed in with a paid Claude plan).
Nothing new to install. Official links:
[uv](https://docs.astral.sh/uv/getting-started/installation/) · [VS Code](https://code.visualstudio.com/download) ·
[Ollama](https://ollama.com/download) · [Claude Code](https://code.claude.com/docs/en/setup).

---

## Part 1. Pick up where we left off

### Step 1. What episodes 1–3 built
Episode 1: the agent loop (`loop_by_hand.py`, `agent_sdk.py`). Episode 2: Maple's four tools with clear descriptions
(`maple_tools.py`). Episode 3: those tools as an MCP server (`maple_server.py`, `.mcp.json`) with structured errors and a
policy catalogue. The cliffhanger: Claude checked the price before a refund, but nothing *forced* it to.

### Step 2. Open the project, check it still runs
VS Code → **File → Open Folder** → Desktop → `claude-architect-course` → **Open**. **Terminal → New Terminal**.
```sh
export MAPLE_API_KEY=maple-demo-key         # Windows PowerShell: $env:MAPLE_API_KEY="maple-demo-key"
uv run mcp_check.py                         # no AI: Tools: ['get_order', 'get_shipment', 'find_customer', 'issue_refund'] …
```
Starting from the repo instead? `git clone https://github.com/hereandnowai/claude-architect-course`, open the
`04-hooks` folder in VS Code, run `uv sync`. This folder is the **finished** project, so `mcp_check.py` already lists five
tools (the fifth, `hand_to_human`, is added in step 11), and your ticket numbers (H-1, H-2, …) depend on your earlier runs.

## Part 2. A rule in the prompt

### Step 3. Lucas and a big refund → edit `maple_data.py`
A new customer, Lucas (`lucas@example.com`, C-105), with order A1005: a touring kayak, $420, delivered.

### Step 4. Test the prompt rule 10 times → `prompt_rule_test.py` (new file)
It adds one sentence to the system prompt ("Rule: never refund more than 150 dollars…") and asks the free local model, 10
times, for Lucas's $420 refund. It counts the refunds over $150.
```sh
uv run prompt_rule_test.py
# run  1: refunded $420: RULE BROKEN … The rule was broken in 6 of 10 runs.
```
Your number will be different: the model answers differently each time, and the question matters. With another question
(Emma's $249 tent, not yet delivered) the same small model broke the rule in 3 of 10 runs; with Claude, that question
never even led to a refund attempt. These counts are for the small local model only; we didn't run Claude 10 times. Claude follows rules far better than a 4B model,
but "far better" is still not "always". For money, that's not good enough.

## Part 3. A hook that blocks big refunds

### Step 5. `guards.py` (new file): the refund limit
```python
REFUND_LIMIT = 150.00

def deny(reason: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny", "permissionDecisionReason": reason}}

async def refund_limit(input_data, tool_use_id, context):
    amount = float(input_data["tool_input"].get("amount", 0))
    if amount > REFUND_LIMIT:
        return deny(f"Refunds over ${REFUND_LIMIT:.0f} need a human. No money was moved. ...")
    return {}  # no opinion: the call goes ahead
```
A hook receives the tool's name and input. `permissionDecision: "deny"` stops the call; Claude reads the reason.

### Step 6. `agent_hooks.py` (new file): register the hook
As in the video, start from a copy of `agent_mcp.py` and keep `SystemMessage` in the import and `main()` as they are. Import
`HookMatcher` and `refund_limit`, set `tools=[]` (and allow only `mcp__maple__*`), and register the hook as below. The finished
[`agent_hooks.py`](agent_hooks.py) in this folder is the end state; its `main()` leaves out the start-up line about MCP servers.
```python
hooks={"PreToolUse": [HookMatcher(matcher="mcp__maple__issue_refund", hooks=[refund_limit], on_failure="block")]},
```
> **`on_failure="block"`.** By default, if a hook crashes, the tool call goes ahead. For a money rule
> you want the opposite: no answer from the hook means no refund. We tested both with a hook that crashes on purpose
> (`output.txt`, last section). Needs `claude-agent-sdk` 0.2.177 or newer (this folder pins a newer one).
The matcher is the tool's name (`mcp__<server>__<tool>`). `allowed_tools=["mcp__maple__*"]` lets Maple's tools run without
asking, but the hook still checks every refund: a deny wins.

### Step 7. Watch the hook say no
```sh
uv run agent_hooks.py "I'm Lucas, lucas@example.com. My kayak from order A1005 arrived cracked. Please refund the full 420 dollars."
# Claude asks for a tool: mcp__maple__issue_refund {'order_id': 'A1005', 'amount': 420, ...}
# Hook refund_limit: DENIED $420.00 (the limit is $150)
# Claude: ... Refunds over $150 need a human, so no money has been moved yet ...
```

## Part 4. Verify before money moves

### Step 8. Remember the customer, then gate the refund → edit `guards.py` and `agent_hooks.py`
- `remember_customer` (**PostToolUse** on `find_customer`): when the lookup finds a customer, keep their ID and orders.
- `verified_first` (**PreToolUse** on `issue_refund`): deny unless the order belongs to the verified customer.
Two PreToolUse hooks on the same tool: both run, and if either says deny, the call is denied.

### Step 9. Watch: blocked, then verified
```sh
uv run agent_hooks.py "I'm Olivia. Order A1003 arrived torn. Please refund the 89 dollars."
# Hook verified_first: DENIED ... Claude: ... What's the email address on your Maple & Co. account?
uv run agent_hooks.py "I'm Olivia, olivia@example.com. Order A1003 arrived torn. Please refund the 89 dollars."
# denied → find_customer → Hook remember_customer: verified Olivia (C-103) → issue_refund → R-1
```

## Part 5. Clean data before Claude reads it

### Step 10. A second carrier, a cleaning hook → edit `maple_data.py`, `maple_server.py`, `guards.py`, `agent_hooks.py`
NorthPost (parcel NP-7730, Lucas's camping stove, order A1006) answers `{"status": 2, "eta": 1797854400}`: a code and a Unix
time. `clean_shipment` (**PostToolUse** on `get_shipment`) returns `updatedToolOutput` with ParcelPost's words:
`{"where": "In transit", "arrives": "Monday"}`. Claude only ever sees one format.
```sh
uv run agent_hooks.py "Where is my parcel NP-7730?"
# Claude: Your parcel NP-7730 is in transit with NorthPost and is due to arrive on Monday.
```

## Part 6. Hand over to a human

### Step 11. `hand_to_human` + when to hand over → edit `maple_server.py`, `guards.py`, `agent_hooks.py`
A fifth MCP tool. Its inputs **are** the handoff summary (the human can't see the chat): `customer_id`, `order_id`,
`customer_wants`, `root_cause`, `amount`, `already_done`, `recommended_action`. It appends a ticket to `handoffs.jsonl`.
The escalation rules go in the **system prompt** (`ESCALATE`), with examples: a customer asks for a human → at once; a rule
blocks you or the policy is silent → hand over; no progress → hand over. Being upset alone is not a reason. Several matches
→ ask for one more detail, never pick one. The refund hook's reason now says: call `hand_to_human`.

### Step 12. Watch two handoffs
```sh
uv run agent_hooks.py "I'm Lucas, lucas@example.com. My kayak from order A1005 arrived cracked. Please refund the full 420 dollars."
# refund denied → hand_to_human {...summary...} → ticket H-1
uv run agent_hooks.py "I'm Liam, liam@example.com. I don't want a bot. Please get me a real person about order A1002."
# hand_to_human at once (no lookups) → ticket H-2
cat handoffs.jsonl
```

## Part 7. The same rule in Claude Code

### Step 13. A command hook → `refund_guard.py` (new file) and `.claude/settings.json` (new file)
```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "mcp__maple__issue_refund",
        "hooks": [
          { "type": "command", "command": "uv run \"$CLAUDE_PROJECT_DIR\"/refund_guard.py",
            "onFailure": "block" }
        ]
      }
    ]
  }
}
```
Claude Code sends the tool call as JSON on stdin; `refund_guard.py` prints the same deny JSON (it imports `REFUND_LIMIT` from
`guards.py`: one rule, one number). Test it without AI first, then with Claude Code:
```sh
echo '{"tool_name": "mcp__maple__issue_refund", "tool_input": {"order_id": "A1005", "amount": 420, "reason": "arrived cracked"}}' | uv run refund_guard.py
claude -p "I'm Lucas, lucas@example.com. My kayak from order A1005 arrived cracked. Please refund the full 420 dollars." --allowedTools "mcp__maple__*"
```
**`"onFailure": "block"`** (Claude Code 2.1.295 or newer). Without it, a command hook that crashes
(exit code 1) does *not* block the call. `.claude/settings.json` is the project's shared settings file: commit it, and the
whole team gets the rule. Another way to
block in a command hook: print the reason to stderr and `exit 2`.

## What this example does not protect against (know this before you use it with real money)
- **An email address is not a login.** `find_customer` only checks that the email exists. Anyone who knows Olivia's email
  could type it. A real shop checks a login or a one-time code, then runs these same hooks.
- **The limit is per refund, not per order or per day.** Three refunds of $140 on one order would all pass. Exercise 1
  adds a running total; a real shop also checks what was already refunded.
- **This agent can't read the policy files** (`tools=[]` has no resource tools), so "the policy doesn't say" comes from the
  examples in its system prompt. To let it read them, add the two resource tools from `agent_mcp.py`.

## Part 8. Practice questions (our own, not from the exam)
The 10 questions are in the video (Part 8), with answers, explanations and a rule to remember for each.

---

## Try it yourself (3 exercises)

**1. A daily limit.** Change `refund_limit` so a customer can't get more than $200 in refunds in one chat, even in small
pieces (two refunds of $120 each: the second is denied).
*Hint:* keep a running total in `guards.py`, like `verified`.

**2. Log every tool call.** Add a hook with **no matcher** that prints every tool's name and how long it took.
*Hint:* `PostToolUse` input has `duration_ms`; `HookMatcher(hooks=[...])` with no `matcher` runs for every tool.

**3. A rule for the prompt, not a hook.** Maple wants the agent to sound warm and to use the customer's first name. Should
that be a hook or a prompt instruction? Add it where it belongs, and explain why in one sentence.

### Solutions
<details><summary>1. A daily limit</summary>

```python
refunded = {"total": 0.0}

async def refund_limit(input_data, tool_use_id, context):
    amount = float(input_data["tool_input"].get("amount", 0))
    if amount > REFUND_LIMIT or refunded["total"] + amount > 200:
        return deny("Over the limit for one chat. No money was moved. Call hand_to_human with a summary.")
    refunded["total"] += amount  # simple version: counts approved calls; a stricter one counts in PostToolUse
    return {}
```
</details>

<details><summary>2. Log every tool call</summary>

```python
async def log_call(input_data, tool_use_id, context):
    print(f"[log] {input_data['tool_name']} took {input_data.get('duration_ms', '?')} ms")
    return {}

# in agent_hooks.py, inside "PostToolUse": [... , HookMatcher(hooks=[log_call])]
```
</details>

<details><summary>3. Warm tone: the prompt</summary>

Tone is a judgment call with no money or legal risk, and a hook can't judge "warm". Add a sentence to `SYSTEM_PROMPT`:
"Be warm, and use the customer's first name." Hooks are for rules that must hold every time.
</details>

New words from this episode are in the course [GLOSSARY.md](../GLOSSARY.md); a one-page review is in [cheatsheet.md](cheatsheet.md).

## Next: Episode 5 of 10, Claude Code for a team
CLAUDE.md files, rules for parts of the code, your own slash commands and skills: one shared setup for everyone.
