# Notes: Claude Certified Architect course, Episode 7 of 10 (Structured data extraction)

Internal notes for building the video: versions, exact paths and commands, decisions, sources. All runs: `output.txt`.

## Versions used (29 Nov 2026)
| Tool | Version |
|---|---|
| macOS / machine | Apple M4 Max |
| uv / Python | 0.11.12 / CPython 3.12 |
| anthropic / claude-agent-sdk / mcp | 2.14.0 / 0.2.189 / 2.3.0 (unchanged from episode 6; no new package) |
| Claude Code | 2.1.332, Claude Max plan login, no ANTHROPIC_API_KEY |
| Model | `claude-haiku-5-5` (model="haiku") for every Claude run; `qwen3.5:4b` (Ollama) for one run, step 4 |

## Exact tree (what the viewer sees; everything else unchanged from episode 6)
```
~/Desktop/claude-architect-course/      ← File → Open Folder; git: main after merging gift-cards (step 2)
├── forms/                       ← step 3 (COPIED): email-1…4.txt, note-1…4.txt, slip-1…4.txt, labels.json
├── maple_data.py                ← step 3 (COPIED: 6 more customers, orders A1007–A1012, parcels PP-7001…7006)
├── return_form.py               ← step 4 (NEW: NAIVE_TOOL, NAIVE_PROMPT) · step 7 (QUESTION_TOOL, HONEST_TOOL, PROMPT) ·
│                                  step 12 (RULES) · step 13 (EXAMPLES)
├── extract_by_hand.py           ← step 4 (NEW: raw message loop, Ollama)
├── extract.py                   ← step 5 (NEW) · step 6 (json version) · step 10 (the retry is shown)
├── score.py                     ← step 5 (NEW: compares results with forms/labels.json, no AI)
├── validate_return.py           ← step 9 (NEW)
├── extraction_check.py          ← step 9 (NEW: team's testing rule: no AI, PASS/FAIL, exit 1)
├── ask_again.py                 ← step 11 (NEW)
├── batch_requests.py            ← step 14 (NEW: builds, checks, NOT sent)
├── review_queue.py              ← steps 15–16 (NEW)
├── CLAUDE.md                    ← EDITED: one command line, one team rule (null or unclear, never a guess)
├── policies/*.md                ← American wording only: "business days", "zippers" (episodes 4–6 say "working days", "zips")
└── results/                     ← written by the scripts: tool, json, honest, rules, examples, batch_requests (.json)
```
Commands, in order: `git add -A` → `git commit -m "CI review: rules, schema, script and git hook"` → `git switch main` →
`git merge gift-cards` → `export MAPLE_API_KEY=maple-demo-key` → `uv run mcp_check.py` → `uv run extract_by_hand.py` →
`uv run extract.py tool` → `uv run score.py tool` → `uv run extract.py json` → `uv run score.py json` →
`uv run extract.py honest` → `uv run score.py honest` → `uv run extraction_check.py` → `uv run ask_again.py` →
`uv run extract.py rules` → `uv run score.py rules` → `uv run extract.py examples` → `uv run score.py examples` →
`uv run batch_requests.py` → `uv run review_queue.py`

## Decisions and findings
1. **Where it ran.** In a copy in our scratch folder (`setting_sources=[]`, own system prompt, no tools but ours, `strict_mcp_config`:
   no CLAUDE.md and none of the owner's connectors load), `env -i` + the plan login. Step 2's git output comes from a practice
   repository (episode 5's code, then episode 6's on gift-cards): the viewer's hashes differ.
2. **Scored fields:** order_id, reason_code, condition, purchased_on, refund_to, stated_total; 11 returns × 6 = 66 values, 17 of them
   not on the form (label null or unclear). Items, quote and calculated_total aren't scored. Labels were written before any run.
3. **The label calls are ours:** boots too small = changed_mind; color not as expected = changed_mind; zipper broken but the box
   "changed my mind" ticked = unclear. Both "wrong" reason codes that remain (Liam, Nora: `other`) are that same policy call: a
   fair discussion, and exactly what confidence sent to a person.
4. **tool vs json:** the Agent SDK has no tool_choice, so `tool` runs on auto: 4 of 12 documents got text, not a call. `json` uses
   output_format (in the docs: a tool call named StructuredOutput, re-prompted on mismatch).
5. **Not done:** `strict: true` and `tool_choice` need Claude's API. Ollama lists tool_choice and the Batches API as not supported.
   batch_requests.py builds the exact request bodies (strict tools, any, claude-haiku-5-5) and checks custom_id and the 16-field
   limit locally. No batch was sent; no batch result is shown. `send_again` is asserted inside batch_requests.py on two tiny made-up results.
6. **Discarded runs** (not in output.txt): an early `naive` version with both tools on auto (3 returns went to
   record_question: the escape hatch); a first one-tool auto run (5 of 12 without a tool call, its text wasn't saved); a first
   `json` run before we captured the text (same totals: 44 of 66, 17 of 17; but Noah's question got no JSON at all in that run,
   while in the saved run it became a return: the docs say to check that the data is there).
7. **honest was saved before two cosmetic edits** to extract.py (how a missing tool call is printed, the json text capture); its path
   through the code didn't change. rules, json and all no-AI scripts ran on the final code, tool and examples before the last print edit.
8. **Retry results:** honest 6 retried: 5 right afterward (note-1, note-2, slip-1, slip-2, slip-4), Liam's 1002 → null. rules and
   examples: 2 retried each; note-1's A10O6 → null both times (a person gets it), slip-3's quote fixed. The same error
   message gave A1006 in one version and null in the two others: a retry is a chance, not a guarantee; our checks run again after it.
9. **Confidence isn't calibrated by itself:** in the honest run the first record for note-1 said A10O6 with order_id confidence 0.95, and
   Liam's wrong reason code had 0.85. With examples, the three wrong values have 0.30, 0.70 and 0.75, so 0.8 separates them.
   66 values are few: say "on our labeled forms".
10. **Plan usage:** about 105 small haiku requests in total (final + discarded) + 1 Ollama run. No API key.
11. **Forms** are dated August–September 2026: they're invented data on the forms, not the date of the video.
12. Scanned slips and handwritten notes are text files ("typed up"): reading images is outside the exam (vision).

## Windows
Not run on Windows. Nothing here is shell-specific except step 2's key: `$env:MAPLE_API_KEY="maple-demo-key"`.

## Sources: see output/claude-architect-07-structured-data/doc.json (official pages, quotes, dates). Exam guide v1.1: 4.2–4.5, 5.5; scenario 6.
