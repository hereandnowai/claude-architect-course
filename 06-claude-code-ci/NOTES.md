# Notes: Claude Certified Architect course, Episode 6 of 10 (Claude Code in CI)

Internal notes for building the video: versions, exact paths and commands, decisions, sources. All runs: `output.txt`.

## Versions used (28 Nov 2026)
| Tool | Version |
|---|---|
| macOS / machine | Apple M4 Max |
| uv / Python | 0.11.12 / CPython 3.12.12 |
| anthropic / claude-agent-sdk / mcp | 2.14.0 / 0.2.189 / 2.3.0 (unchanged from episode 5) |
| Claude Code | 2.1.332, Claude Max plan login, no ANTHROPIC_API_KEY |
| Model in the runs | `claude-opus-5-5` for the plain `claude -p` runs (steps 3–5: the owner's user settings pick it); `claude-sonnet-5-5` for every run with `--setting-sources project` (steps 7–16: the plan's default once user settings are skipped) |

## Exact steps and paths (what the viewer sees)
```
~/Desktop/claude-architect-course/      ← File → Open Folder (the same folder as episodes 1–5); git: main = end of ep5
├── review/findings.schema.json  ← step 5 (NEW: the shape of a finding; 7 fields + optional "earlier")
├── pr/gift-card-refunds.patch   ← step 6 (COPIED from our repo: Ethan's change; untracked)
├── CLAUDE.md                    ← step 8 (EDITED: "## Code review rules")
├── ci_review.py                 ← step 11 (NEW: 104 lines, stdlib only)
├── .gitignore                   ← step 11 (EDITED: review/last-findings.json, review/comments.json)
├── .githooks/pre-push           ← step 12 (NEW: guard_check.py, then ci_review.py; chmod +x)
├── refund_check.py              ← step 14 (NEW: three concrete examples; follows ep5's testing rule: *_check.py, PASS/FAIL, exit 1)
├── maple_data.py maple_server.py maple_tools.py mcp_check.py policies/refunds.md
│                                ← step 6 (Ethan's patch) · step 15 (Claude's fix in maple_data.py + maple_server.py;
│                                  the debug line deleted by hand; Sophia's policy line)
└── (everything else from episodes 1–5, unchanged)
../maple-team.git                ← step 12 (a bare repository: a stand-in for the team's shared repo)
```
Commands, in order: `export MAPLE_API_KEY=maple-demo-key` → `uv run mcp_check.py` → `git status` →
`claude -p "In one sentence, what does maple_server.py do?"` → (same) `--output-format json` →
`claude -p "List the tools in maple_server.py." --output-format json --json-schema '{…tools…}'` → (review/findings.schema.json) →
`git switch -c gift-cards` → `git apply pr/gift-card-refunds.patch` → `git commit -am "Gift-card refunds (10% extra)"` →
`git diff main --stat` → `git diff main | claude -p "Review this pull request." --setting-sources project --strict-mcp-config` →
(same + "Be conservative…") → (CLAUDE.md rules) → `git diff main | claude -p "Review the pull request diff on stdin. Follow the
code review rules in CLAUDE.md." --setting-sources project --strict-mcp-config --output-format json --json-schema "$(cat review/findings.schema.json)"` →
[step 9 experiment in a throw-away copy] → (ci_review.py) `uv run ci_review.py` → (.githooks/pre-push) `chmod +x .githooks/pre-push` →
`git init --bare ../maple-team.git` → `git remote add origin ../maple-team.git` → `git push origin main` →
`git config core.hooksPath .githooks` → `git push -u origin gift-cards` (blocked) → (refund_check.py) `uv run refund_check.py` →
`git add refund_check.py` → `git commit -m "Tests first: three refund examples"` → `claude -p "Make refund_check.py pass. …"
--setting-sources project --strict-mcp-config --allowedTools "Read,Edit,Bash(uv run refund_check.py)"` → (delete the debug line;
policy line) → `git add maple_data.py maple_server.py policies/refunds.md` → `git commit -m "Fix the refund limit and the renamed
field; no key in the logs; gift-card policy"` → `git push -u origin gift-cards` (passes).

## Decisions and findings
1. **Test location.** Runs in `~/Desktop/claude-architect-course` (a copy of episode 5's final code, a fresh git repo with one
   commit "Maple's support agent: episodes 1 to 5"), deleted afterwards. Not under /private/tmp: Claude Code loaded no CLAUDE.md
   there (episode 5's finding; our early scratch experiments had that flaw and were redone here). Not inside yt-rr (its own
   CLAUDE.md would load). Every claude run: `env -i HOME PATH USER LANG TERM SHELL MAPLE_API_KEY=maple-demo-key` + the plan login.
2. **Global git excludes** on this Mac ignore `.claude/` and `CLAUDE.md`; the test repo sets `core.excludesFile /dev/null`.
   The course repo commit must force-add them (`git add -f`), as in episodes 4–5.
3. **Flags for CI on a plan.** `--bare` is the docs' recommended mode for scripts and CI, but it never reads the plan login
   (headless docs: "bare mode doesn't use your subscription login"). So the review runs use `--setting-sources project`
   (only the repo's settings; the owner's model choice, auto mode and plugins stay out) and `--strict-mcp-config` (no MCP
   servers: the owner's claude.ai connectors and Maple's server don't load). `--tools` picks the tools: none for per-file
   passes, `Read,Grep,Glob` for the cross-file pass. Step 3–5 runs are plain `claude -p`, like the viewer types them.
4. **Ethan's patch** (pr/gift-card-refunds.patch, made by a script from episode 5's code): three planted problems
   (gift-card refunds skip the price limit; a debug print of `MAPLE_API_KEY`; `price` renamed `total` in maple_data.py while
   maple_server.py still reads `order["price"]` → KeyError in every refund through the server; mcp_check.py shows
   "Error executing tool issue_refund"). Claude also found a FOURTH real problem we didn't plant: the 10% bonus is added
   after episode 4's $150.00 approval hooks (`refund_limit`, `refund_guard.py`), so $140.00 becomes a $154.00 gift card
   with no person approving it. The video tells it that way.
5. **Vague vs explicit (one run each; not statistics):** vague = 13 items (4 real: crash, key, no cap, bonus past approval;
   + non-boolean flag, a check that can't fail, 2 policy questions, 2 minor wording items, 3 pre-existing issues).
   "Be conservative" = 3 findings + 2 "policy questions" (5 items). Explicit rules + schema = exactly 4 findings, all high.
6. **Self-review vs fresh reviewer (step 9, a throw-away copy on main):** the writer was told "gift cards are only store
   credit, so they don't need the price limit". It implemented that and warned about the policy. Same-session review:
   4 findings (2 high, 2 medium), quote: "The task asked for no limit, but the policy does not allow that exception";
   it rated "refunds go to the original payment method" and the $150.00 approval bypass as medium. Fresh review: 3
   findings, all high. Honest framing: modern Claude is careful; the writer still carries its reasons into the review.
7. **ci_review.py runs (final code):** run A (step 11): 3 comments F1 no cap (per-file), F2 key (per-file), F4 crash
   (cross-file); 2 for a person (F3 policy wording, F5 "price" still in tool descriptions); CHECK FAILED. Run B (the hook,
   step 12): 5 comments (F1, F2, F3 still open; the crash again as F6 at maple_server.py:80, because Claude didn't link it to
   F4; F7 the bonus past the approval limit), push blocked. Run C (step 16): fixed F1, F4, F2, F3, F6, F7; 0 comments;
   1 for a person; CHECK PASSED; the push went through. Per-file passes never found the crash: only the cross-file pass did.
8. **Two code changes during testing** (before the final runs A–C, which used the final code): the gate now blocks only on
   findings Claude is sure of (confidence ≥ 0.8: an earlier run failed with 0 comments because two unsure "high" findings
   counted), and an earlier id is never given to two findings. Earlier runs are in our scratch notes, not in output.txt.
   **Third change, after the runs (29 Nov):** `claude()` used to read a missing `structured_output` as "no findings", so a
   broken run passed the check. It now stops with `REVIEW STOPPED: …` and exit code 1 in four cases: exit code not 0, not JSON,
   `is_error`, no `structured_output`. Tested without a model: a stand-in `claude` script first on PATH (end of output.txt).
   Runs A–C were made before this change; a valid answer is handled the same way, so their output stands.
9. **Sophia's decision.** Run B asked whether the $150.00 approval limit applies before or after the bonus. That's a business
   decision, so a person makes it: "Every limit in this policy applies to the refund; the 10% extra comes on top." Our first
   wording ("the limits above…") was caught by the review (the $150.00 line is below it) and rewritten before the final runs.
10. **Claude's fix (step 15):** one run, 11 turns, ~38 s: moved the total check before the gift-card branch, `price` →
    `total` in the server, ran refund_check.py (3 of 3). It listed the key in the logs and the approval bypass as
    "left unchanged" (we limited it to two files). One combined Bash command it tried was denied (not in --allowedTools).
11. **CI setup stays uncommitted on the branch** (CLAUDE.md rules, review/, ci_review.py, .githooks/, .gitignore) so the
    review only sees Ethan's commits (`git diff main...HEAD`). README says to commit the setup to main afterwards.
12. **GitHub Actions** is shown from the official docs only: it needs a secret the viewer creates (API key, or
    `claude setup-token` on Pro/Max/Team/Enterprise). We never create, read or store a token, and ship no untested workflow.
13. **Plan usage:** about 60 short claude runs in total (experiments + final), all on the plan; no API key.
14. **Timeless:** no dates in outputs shown. JSON cost fields (`total_cost_usd`) aren't shown: client-side estimates, and
    pricing is outside the exam.

15. **Hook crash fix (29 Nov, from 04-hooks, tested there):** `on_failure="block"` in agent_hooks.py and `"onFailure": "block"` in
    .claude/settings.json. Not shown on screen in this episode; here only checked: the JSON parses, `import agent_hooks` works.

## Windows
Not run on Windows. `ci_review.py` finds `claude` with `shutil.which`, so `claude.cmd` works. Set the key with
`$env:MAPLE_API_KEY="maple-demo-key"`. Git for Windows runs `.githooks/pre-push` with its bundled shell. The `$(cat …)`
in step 8 is bash/zsh; in PowerShell use `--json-schema (Get-Content review/findings.schema.json -Raw)`.

## Sources (docs pages shown, in video/claude-architect-06-claude-code-ci/shots/SOURCES.md)
- Run Claude Code programmatically (-p, output formats, --json-schema, structured_output, --bare): https://code.claude.com/docs/en/headless
- Claude Code GitHub Actions (setup, secrets, claude_code_oauth_token, review workflow, CLAUDE.md): https://code.claude.com/docs/en/github-actions
- Best practices (fresh reviewer, "will always find something", interview pattern): https://code.claude.com/docs/en/best-practices
- CLI help: `claude --help` (2.1.332): -p/--print, --output-format text|json|stream-json, --json-schema, --setting-sources, --strict-mcp-config, --tools
- Exam guide v1.1: task statements 3.5, 3.6, 4.1, 4.6; scenario 5.
