# Notes: Claude Certified Architect course, Episode 5 of 10 (Claude Code for a team)

Internal notes for building the video: versions, exact paths and tree, decisions, sources. All runs: `output.txt`.

## Versions used (28 Nov 2026)
| Tool | Version |
|---|---|
| macOS / machine | 26.7.3, Apple M4 Max |
| uv / Python | 0.11.12 / CPython 3.12.12 |
| anthropic / claude-agent-sdk / mcp | 2.14.0 / 0.2.189 / 2.3.0 (unchanged) |
| Claude Code | 2.1.332, Claude Max plan login, no ANTHROPIC_API_KEY |
| Model | `claude-opus-5-5` (plan default, from the init message) |
| git | the Mac's git; repo-local identity "Sophia <sophia@example.com>" for the test repo |

## Exact steps and paths (what the viewer sees)
```
~/Desktop/claude-architect-course/          ← File → Open Folder (the same folder as episodes 1–4)
├── .claude/
│   ├── commands/check-all.md         ← step 10 (NEW)
│   ├── hooks/log_instructions.py     ← step 9 (NEW; committed, but only switched on by your local settings)
│   ├── rules/policies.md             ← step 8 (NEW; step 11: the money example changed to "$150.00")
│   ├── rules/testing.md              ← step 8 (NEW)
│   ├── skills/policy-audit/SKILL.md  ← step 11 (NEW; step 12: argument-hint quoted)
│   ├── settings.json                 (episode 4)
│   └── settings.local.json           ← step 9 (NEW, personal, git-ignored)
├── CLAUDE.md                ← step 4 (NEW, 14 lines) · step 6 (EDITED: + "## Maple's policies" with two @imports)
├── CLAUDE.local.md          ← step 5 (NEW, Sophia's own, git-ignored)
├── .gitignore               ← step 5 (EDITED: CLAUDE.local.md, .claude/settings.local.json, .claude/instructions.log)
├── guard_check.py           ← step 9 (NEW, written by Claude Code) · step 14 (EDITED by the plan)
├── maple_server.py          ← step 13 (EDITED: amount must be > 0) · step 14 (EDITED: reason_code)
├── mcp_check.py             ← step 13 (EDITED: two new checks) · step 14 (EDITED)
├── policies/refunds.md      ← step 11 (EDITED: $150.00 + "your own orders") · step 14 (EDITED: reason bullet)
├── maple_data.py maple_tools.py guards.py agent_hooks.py refund_guard.py   ← step 14 (EDITED by the plan)
└── everything else from episodes 1–4, unchanged
```
Commands, in order: (Open Folder) → `export MAPLE_API_KEY=maple-demo-key` → `uv run mcp_check.py` → `git status` → `git add .` →
`git commit -m "Maple's support agent: episodes 1 to 4"` → (CLAUDE.md) `claude -p "I'm new on the team. …" --tools ""` →
(CLAUDE.local.md, .gitignore) `git status --short` → `git add .` → `git commit -m "Team instructions for Claude Code: CLAUDE.md"` →
`cd ~/Desktop` → `git clone claude-architect-course ethan-claude-architect-course` → `ls -A ethan-claude-architect-course` →
`claude` + `/memory` in each folder → (CLAUDE.md imports) `claude -p "A customer asks: how many days …" --tools ""` → `git commit` →
`claude` + `/memory`, `/context all` → (rules) (hook, settings.local.json) `claude -p "Write guard_check.py: …" --permission-mode acceptEdits
--allowedTools "Read Write Glob Grep"` → `cat .claude/instructions.log` → `uv run guard_check.py` → (command) `claude -p "/check-all"` →
(skill) `claude -p "/policy-audit refunds"` → `claude -p "The policy audit found two rules …" --permission-mode acceptEdits` →
`git diff policies/` → `claude` + type `/policy` Tab → `git add . && git commit` → `claude -p "Bug: issue_refund …" --permission-mode
acceptEdits` → `git diff` → `uv run mcp_check.py` → `git commit` → `claude -p "Maple wants every refund …" --permission-mode plan` →
`git status` → `claude -p "Go ahead with the plan. …" --resume <id> --permission-mode acceptEdits` → `git diff --stat` →
`claude -p "/check-all"` → `git commit`.

## Decisions and findings
1. **Test location.** Runs in `~/Desktop/claude-architect-course` (a copy of episode 4's final code, deleted afterwards).
   Not inside the yt-rr repo (its own CLAUDE.md would load as a parent) and not in a temp folder: Claude Code loaded no
   CLAUDE.md at all in a folder under /private/tmp (tested twice). Clean environment for every run (`env -i` + the plan
   login), `--strict-mcp-config --mcp-config .mcp.json` so only Maple's server is connected (our account's connectors are private).
2. **The Mac's global git excludes ignore `.claude/` and `CLAUDE.md`** (owner's ~/.config/git/ignore, 19 Nov 2026). The test
   repo overrides that locally (`core.excludesFile`). A normal git install doesn't ignore them. **When the course repo is
   committed, force-add these files** (`git add -f`), for episode 4's `.claude/settings.json` too.
3. **Permission mode.** This Mac's default mode is `auto`; viewers start in `default` (manual). The command and skill runs use
   `--permission-mode default`, the edit runs `acceptEdits`, the plan `plan`. In the first /check-all try (auto mode) Claude
   wrapped the commands (`export … && …; echo EXIT=$?`); the command now says "Run each command exactly as written, on its own",
   and in default mode both ran pre-approved by `allowed-tools` (0 permission denials).
4. **Personal vs team, shown for real.** Ethan's clone has CLAUDE.md, not CLAUDE.local.md; `/memory` lists *CLAUDE.local.md*
   only in Sophia's folder. The owner has no ~/.claude/CLAUDE.md, so /memory shows the "User instructions — Saved in
   ~/.claude/CLAUDE.md" entry for a file that doesn't exist yet (the docs: "The list includes … entries for files that don't exist yet").
   We never write into the owner's own ~/.claude (personal skill variants are explained, not created).
5. **/memory vs /context all.** The guide says /memory verifies which files are loaded. Today /memory lists and opens them;
   `/context all` (interactive) shows **Memory files**: CLAUDE.md 304 tokens, policies/refunds.md 79, policies/returns.md 99,
   CLAUDE.local.md 62. In `claude -p "/context all"` the Memory files section didn't appear (print mode), so we captured the
   interactive screen (a pseudo-terminal, no prompt sent). The rest of /context lists our own skills: not shown.
6. **The import test** used `--tools ""`, so the answer can only come from context: 45 days and 5 working days came from the
   imported policy files. Claude answered in short bullet points (not proof of CLAUDE.local.md: step 4's answer had them before that file existed).
7. **Path rule, proven by a hook.** `InstructionsLoaded` (docs: hooks page) logs `load_reason`; the testing rule loaded as
   `path_glob_match … <- mcp_check.py` when Claude read mcp_check.py, before it wrote guard_check.py. Claude's own summary
   says it followed `.claude/rules/testing.md` (PASS/FAIL, exit 1), and it noticed "$150" in refund_guard.py breaks the
   CLAUDE.md money rule (left alone). Bash (running the test) was denied in acceptEdits mode, so we ran it ourselves.
8. **Two instruction files disagreed** (policies rule: "150 US dollars"; CLAUDE.md: "$89.00" style). Claude chose $150.00
   and said why. We changed the rule's example to "$150.00 (money as in CLAUDE.md)": keep instruction files consistent (docs:
   "if two instructions contradict each other, Claude may pick one arbitrarily").
9. **The audit (forked Explore sub-agent)**: 7 tool calls inside the fork, main conversation 0 turns, one table returned
   (33 s). It used Bash although `allowed-tools` listed Read Grep Glob, and one Bash call was denied (needs approval in
   default mode): `allowed-tools` pre-approves, it doesn't restrict (docs). Found: $150 limit and verified-customer rule
   enforced in code but missing from the policy; photo / 5 working days not enforced.
10. **Claude invoked a skill by itself.** After fixing refunds.md, Claude tried `Skill(policy-audit)` because the policies
    rule says to run it; in -p default mode that needs approval (denied). Shown as: skills can be invoked by you or by Claude
    (`disable-model-invocation: true` stops that).
11. **argument-hint must be quoted.** Unquoted `[policy name, like refunds]` is a YAML list; the menu showed
    "policy name,like refunds". Quoted, it shows `[policy name, like refunds]`.
12. **Plan mode in -p**: Claude explored (4 reads/searches, no Explore sub-agent this time), wrote it to ~/.claude/plans/
    (copied into output.txt, then deleted from the owner's folder) and said ExitPlanMode isn't available in this session, so it
    printed the plan; nothing changed (`git status` clean). Interactive plan approval (Shift+Tab, the approve menu) is shown
    from the docs page and a real status-bar capture ("⏸ plan mode on"). Then `--resume` + acceptEdits built it: 33 turns,
    143 s, 9 files, +110 −40. Its own check runs were denied (acceptEdits doesn't approve Bash); `/check-all` in default mode
    then passed both checks, and `guard_check.py` shows 5 PASS lines.
13. **Side effect of the plan, seen for real:** the new tool description says "damaged (… ask for a photo)", so in the Agent
    SDK run Claude asked Olivia for a photo before the $89 refund (episode 4's run refunded at once). Correct per the policy.
14. **Explore sub-agent**: our real Explore run is `/policy-audit` (agent: Explore). Claude didn't pick Explore by itself in the
    plan run; the video says so and shows the docs page for the automatic case.
15. **Plan usage:** 11 claude runs on the plan (2 with no tools, 9 with tools; the build was the biggest), 1 Agent SDK run,
    plus 5 interactive captures with no prompt sent. Small probes before the build used Haiku in a scratch folder.
16. **Timeless:** no dates in any shown answer. Interactive captures show "Opus 5.5 · Claude Max" in the banner (cropped in
    the video to the relevant lines).

## Windows
Not run on Windows. `$env:MAPLE_API_KEY="maple-demo-key"`; `git` from git-scm.com; the logger hook uses `uv run`, so no
`python3` is needed.

## Sources (docs pages shown, in video/claude-architect-05-claude-code-team/shots/SOURCES.md)
- Memory (CLAUDE.md levels, CLAUDE.local.md, @imports, rules with paths, /memory, /context all): https://code.claude.com/docs/en/memory
- Skills (commands merged into skills, frontmatter, context: fork, allowed-tools, argument-hint, name precedence): https://code.claude.com/docs/en/skills
- Permission modes (plan mode, Shift+Tab, approval): https://code.claude.com/docs/en/permission-modes
- Sub-agents (Explore): https://code.claude.com/docs/en/sub-agents
- Settings (shared vs local vs user): https://code.claude.com/docs/en/settings
- Hooks (InstructionsLoaded): https://code.claude.com/docs/en/hooks
- Exam guide v1.1, task statements 3.1–3.4 (saved text, lines 567–697)
