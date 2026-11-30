# Episode 4 cheatsheet: rules that matter

**Claude Certified Architect – Foundations · Episode 4 of 10 · HERE AND NOW AI** (our own summary, not exam content)

| The question | The rule |
|---|---|
| Prompt or hook? | Money, identity, compliance: a **hook** (code, every time). Tone and judgment calls: the **prompt**, with examples. |
| What if a hook crashes? | By default the tool call **goes ahead**. For a rule about money, set `on_failure="block"` (Agent SDK) or `"onFailure": "block"` (settings.json). |
| How sure is a prompt rule? | Probabilistic. It *usually* holds. "Usually" isn't good enough when one miss costs money. |
| Before a tool runs | **PreToolUse**: allow, deny, ask (or defer). `permissionDecision: "deny"` + a reason Claude reads. |
| After a tool runs | **PostToolUse**: remember a result, add context, or replace the output (`updatedToolOutput`) before Claude reads it. |
| Two hooks disagree | **deny** beats defer, beats ask, beats allow. One deny blocks the call. |
| Order of steps matters (verify, then refund) | A **prerequisite gate**: a PreToolUse hook denies the refund until the verify step has run. |
| Tools return different formats | Normalize in a **PostToolUse** hook, so the model sees one format. |
| Blocked by a rule | Don't just stop: **redirect**, e.g. hand the chat to a human. |
| Handoff summary | Must stand alone: customer ID, order, what they want, root cause, amount, what was done, recommended action. |
| Customer asks for a human | Hand over **at once**. Don't investigate first. |
| Customer is upset, issue is simple | Say sorry and **offer to fix it**; hand over if they ask again. Sentiment alone isn't a trigger. |
| Policy is silent on the request | **Escalate.** Don't invent a policy. |
| Several matches (two customers) | **Ask for one more detail.** Never pick one by a guess. |
| Model's own confidence score | Not a reliable escalation trigger. Use explicit criteria. |
| Claude Code | Same idea: `.claude/settings.json` → `"hooks": {"PreToolUse": [{"matcher": …, "hooks": [{"type": "command", …}]}]}`. Exit 2 or JSON deny blocks. |
| Matchers | Tool name, e.g. `mcp__maple__issue_refund`; `Write\|Edit` = a list; other characters = a regular expression; empty = all. |

Task statements: **1.4** multi-step workflows with enforcement and handoff · **1.5** Agent SDK hooks for interception and
normalization (Domain 1, 27%) · **5.2** escalation and ambiguity (Domain 5, 15%).
