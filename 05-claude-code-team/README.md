# Claude Certified Architect – Foundations, Episode 5 of 10: Claude Code for a Team

**HERE AND NOW AI** · *AI is Good*

Episode 5 of our **Claude Certified Architect – Foundations** exam-prep course on the
[HERE AND NOW AI YouTube channel](https://youtube.com/@hereandnow_ai).
We continue the project from [episode 4](../04-hooks/): Maple & Co.'s support agent, for a made-up outdoor-gear shop.
Maple's agent now has rules it can't break. But a *team* builds it: Sophia, the team lead, and Ethan, who just joined.
Today we set up Claude Code once, commit it, and every teammate's Claude follows the same rules.

- **A git repository with commits:** what you commit reaches every teammate; what you don't, stays on your laptop.
- **CLAUDE.md for the whole team**, **CLAUDE.local.md** just for you, and **@imports** for Maple's policies.
- **Rules that load by path:** `.claude/rules/` files with `paths:` load only when Claude touches a matching file.
- **A team slash command** (`/check-all`) and **a skill that runs in its own sub-agent** (`/policy-audit`, `context: fork`).
- **Plan mode or just do it:** a one-function fix done directly, a nine-file change planned first.

Exam coverage: Domain 3, Claude Code Configuration & Workflows (20% of the exam), task statements **3.1, 3.2, 3.3, 3.4**.

> Independent course: not affiliated with or endorsed by Anthropic. Claude is a trademark of Anthropic, PBC.
> We never use real exam questions (candidates sign a confidentiality agreement); all practice questions are our own.

**The decision of this episode:** *where does this instruction belong?*

| The instruction is… | Put it in |
|---|---|
| for everyone, in every session | the project `CLAUDE.md` (committed) |
| only for you, in this project | `CLAUDE.local.md` (git-ignored) |
| only for you, in every project | `~/.claude/CLAUDE.md` (your home folder; never in the repo) |
| only for some files (tests, policies…) | a rule in `.claude/rules/` with `paths:` |
| a procedure you run when you need it | a command or skill (`/check-all`, `/policy-audit`) |
| a must-never (money, safety) | a hook (episode 4) |

And for every change: **plan first, or just do it?**

**6 parts, 14 steps.** Tick each one as you go.

| Part | Step | |
|---|---|---|
| 1. Pick up where we left off | 1. What episodes 1–4 built · 2. Open the project, check it still runs | ☐ ☐ |
| 2. One CLAUDE.md for the whole team (3.1) | 3. Save a first version with git · 4. Write the team's CLAUDE.md · 5. Personal notes stay personal · 6. Import Maple's policies · 7. Check what loaded | ☐ ☐ ☐ ☐ ☐ |
| 3. Rules that load by path (3.3) | 8. Split topics into `.claude/rules` · 9. Watch a rule load only when needed | ☐ ☐ |
| 4. Commands and skills (3.2) | 10. A team command: `/check-all` · 11. A skill in its own sub-agent: `/policy-audit` · 12. argument-hint, allowed-tools, your own variants | ☐ ☐ ☐ |
| 5. Plan first, or just do it? (3.4) | 13. A one-function fix: just do it · 14. A bigger change: plan mode first | ☐ ☐ |
| 6. Exam lens + practice | 10 practice questions (in the video) | |

You need episode 1's setup (uv, VS Code, Ollama with `qwen3.5:4b`, Claude Code signed in with a paid Claude plan) and
**git** (check with `git --version`). Official links:
[git](https://git-scm.com/downloads) · [uv](https://docs.astral.sh/uv/getting-started/installation/) ·
[VS Code](https://code.visualstudio.com/download) · [Ollama](https://ollama.com/download) ·
[Claude Code](https://code.claude.com/docs/en/setup).

---

## Background the exam takes for granted (1 minute)

- **A git repository** is a project folder whose history git records. `uv init` already made one in episode 1 (the hidden
  `.git` folder), if git was installed at that time and the folder wasn't inside another repository. No `.git`? See step 3. A **commit** is a saved snapshot. A teammate **clones** the repository to get their own full copy.
  Files you commit reach every teammate; files you don't commit stay on your laptop.
- **Team settings vs your own settings.** Claude Code reads settings and instructions from three kinds of places:

| Place | Who it's for | In git? |
|---|---|---|
| `CLAUDE.md`, `.claude/settings.json`, `.claude/rules/`, `.claude/commands/`, `.claude/skills/` | the whole team, this project | yes, commit them |
| `CLAUDE.local.md`, `.claude/settings.local.json` | only you, this project | no (git-ignored) |
| `~/.claude/CLAUDE.md`, `~/.claude/settings.json`, `~/.claude/skills/` (your home folder) | only you, every project | no (not in the project at all) |

## Part 1. Pick up where we left off

### Step 1. What episodes 1–4 built
Episode 1: the agent loop (`loop_by_hand.py`, `agent_sdk.py`). Episode 2: Maple's tools with clear descriptions
(`maple_tools.py`). Episode 3: the tools as an MCP server (`maple_server.py`, `.mcp.json`) with structured errors. Episode 4:
rules the agent can't break: hooks in `guards.py` (a $150 refund limit, verify the customer first, clean carrier data), a
`hand_to_human` tool, and the same refund rule for Claude Code (`.claude/settings.json` + `refund_guard.py`).

### Step 2. Open the project, check it still runs
VS Code → **File → Open Folder** → Desktop → `claude-architect-course` → **Open**. **Terminal → New Terminal**.
```sh
export MAPLE_API_KEY=maple-demo-key          # Windows PowerShell: $env:MAPLE_API_KEY="maple-demo-key"
uv run mcp_check.py                          # Tools: ['get_order', 'get_shipment', 'find_customer', 'issue_refund', 'hand_to_human'] …
```

**Start here if you don't have the project from episodes 1–4.** The `05-claude-code-team` folder is the **finished result** of
this episode: every file you'd create is already there. To build along, start from episode 4's finished folder, copied
**out of** the clone (inside the clone you'd be working in the course's own git repository):
```sh
cd ~/Desktop
git clone https://github.com/hereandnowai/claude-architect-course course-repo
cp -R course-repo/04-hooks claude-architect-course      # Windows PowerShell: Copy-Item -Recurse course-repo/04-hooks claude-architect-course
cd claude-architect-course
git init
uv sync
```
Then open `claude-architect-course` in VS Code and continue with this step. What differs from the video: the first commit has
more than 28 files, because episode 4's folder also contains its notes, cheatsheet and recorded output (we counted 32 files).
`git status` in step 3 still says *No commits yet*, because `git init` made a new repository. In step 5, `git clone` takes
this folder. Only want to run the finished code? Open `05-claude-code-team`, run `uv sync`, and skip steps 3 to 14.

## Part 2. One CLAUDE.md for the whole team (3.1)

### Step 3. Save a first version with git
No hidden `.git` folder in your project (check with `ls -a`)? `uv init` makes one only if git is installed, and without git it
doesn't write a `.gitignore` either. Do this **before** the first `git add .`:
```sh
git init
```
Then make sure there is a `.gitignore` file in the project folder, with at least these lines (otherwise `git add .` would save
the whole virtual environment):
```text
__pycache__/
.venv
handoffs.jsonl
```
Now the first commit:
```sh
git status                                   # No commits yet · Untracked files: …
git add .
git commit -m "Maple's support agent: episodes 1 to 4"
# [main (root-commit) 796ed20] Maple's support agent: episodes 1 to 4
#  28 files changed, 1770 insertions(+)
```
First commit on this computer? git asks who you are once: `git config --global user.name "Your Name"` and
`git config --global user.email "you@example.com"`.

### Step 4. Write the team's CLAUDE.md → `CLAUDE.md` (new file, project root)
Commands, team rules, short and concrete (see the file). Test it with no tools at all, so the answer can only come from
the instructions:
```sh
claude -p "I'm new on the team. How do I test Maple's MCP server without AI, and how do we write money? Two short lines." --tools ""
# - Test the MCP server without AI: run export MAPLE_API_KEY=maple-demo-key, then uv run mcp_check.py.
# - Writing money: use a dollar sign and two decimals, like $89.00.
```

### Step 5. Personal notes stay personal → `CLAUDE.local.md` (new file) + `.gitignore`
Sophia's own preferences go in `CLAUDE.local.md` (in this repo: `CLAUDE.local.md.example`; rename it to try it).
Add it to `.gitignore` (with `.claude/settings.local.json` and `.claude/instructions.log`), then commit:
```sh
git add . && git commit -m "Team instructions for Claude Code: CLAUDE.md"     # 2 files: CLAUDE.md, .gitignore
cd ~/Desktop
git clone claude-architect-course ethan-claude-architect-course               # what Ethan gets
```
To compare, start `claude` in each folder: `cd ~/Desktop/claude-architect-course` (Sophia) and, in a second terminal,
`cd ~/Desktop/ethan-claude-architect-course` (Ethan). Leave Claude Code with `/exit`, and **go back before the next step**:
`cd ~/Desktop/claude-architect-course`. Everything from here on runs in that folder.

Ethan's copy has `CLAUDE.md`, but no `CLAUDE.local.md`. Type `/memory` in Claude Code in each folder:
Sophia's lists *Project instructions* and *CLAUDE.local.md*; Ethan's lists only *Project instructions*.
The exam's version of the same trap: a rule in **your** `~/.claude/CLAUDE.md` never reaches a teammate.

### Step 6. Import Maple's policies → edit `CLAUDE.md`
```markdown
## Maple's policies
@policies/refunds.md
@policies/returns.md
```
```sh
claude -p "A customer asks: how many days do I have to return unused items, and how fast does a refund reach my card? Answer in two short lines." --tools ""
# - Returns: You have 45 days from delivery to return unused items. …
# - Refunds: The money goes back to your original card within 5 working days.
git add . && git commit -m "Import Maple's refund and return policies into CLAUDE.md"
```
Imports keep CLAUDE.md tidy, but they don't save context: imported files load at the start, with the main file.

### Step 7. Check what loaded
In interactive Claude Code: `/memory` lists the instruction files (and lets you open them); `/context all` shows what is
really in the context window, under **Memory files**: `CLAUDE.md`, `policies/refunds.md`, `policies/returns.md`,
`CLAUDE.local.md`.

## Part 3. Rules that load by path (3.3)

### Step 8. Split topics into `.claude/rules` → `testing.md`, `policies.md` (new files)
```markdown
---
paths:
  - "**/*_check.py"
  - "**/*_test.py"
---
# Test scripts
- A *_check.py file never calls an AI model: it must run free, offline and in seconds.
- Print one line per check: PASS or FAIL, then what was checked.
- Exit with code 1 if any check fails, so a script or CI can see it.
```
`policies.md` uses `paths: ["policies/**/*.md"]`. Test files can sit in any folder: one glob finds them all.

### Step 9. Watch a rule load only when needed → `.claude/hooks/log_instructions.py` + `.claude/settings.local.json`
A tiny `InstructionsLoaded` hook (just for you, so it goes in your *local* settings) writes every instruction file that
loads, and why, to `.claude/instructions.log` (in this repo: `settings.local.json.example`).
```sh
claude -p "Write guard_check.py: a test for refund_guard.py that needs no AI. Send it a 420 dollar refund and an 89 dollar refund, the way Claude Code would. Look at mcp_check.py first, for our style." --permission-mode acceptEdits --allowedTools "Read Write Glob Grep"
cat .claude/instructions.log
# session_start: CLAUDE.md · include: policies/refunds.md · include: policies/returns.md · session_start: CLAUDE.local.md
# path_glob_match: .claude/rules/testing.md  <- mcp_check.py
uv run guard_check.py
# PASS  $420.00 refund on A1002 is denied
# PASS  $89.00 refund on A1001 is allowed
```
The testing rule loaded the moment Claude read `mcp_check.py`, and `guard_check.py` follows it.

`--allowedTools` lists tools that run **without asking**; it doesn't take the other tools away. To restrict which built-in tools
Claude has at all, use `--tools` (step 4 used `--tools ""`: none).

**What you see when you run these commands.** Plain `claude -p` prints only Claude's final answer. The "Claude: Read …" lines in
the video come from the same runs with `--output-format stream-json --verbose`, one tool call per line, shortened.

## Part 4. Commands and skills (3.2)

### Step 10. A team command → `.claude/commands/check-all.md` (new file)
```markdown
---
description: Run Maple's checks that need no AI, and report PASS or FAIL for each one.
allowed-tools: Bash(uv run mcp_check.py) Bash(uv run guard_check.py)
---
Run Maple's no-AI checks. Run each command exactly as written, on its own: …
```
```sh
claude -p "/check-all" --permission-mode default
# - PASS: mcp_check.py. All 5 tools and the policies resource responded. …
# - PASS: guard_check.py. The $420.00 refund on A1002 was denied and the $89.00 refund on A1001 was allowed.
```
It's in the repo, so every teammate gets `/check-all` when they pull. (`~/.claude/commands/` would be yours alone.)
Today's Claude Code calls this the older format: "Custom commands have been merged into skills". Command files still work.

### Step 11. A skill in its own sub-agent → `.claude/skills/policy-audit/SKILL.md` (new file)
```yaml
---
name: policy-audit
description: Compare one of Maple's policy files with the Python code that enforces it, and list every mismatch. …
argument-hint: "[policy name, like refunds]"
context: fork
agent: Explore
allowed-tools: Read Grep Glob
---
```
```sh
claude -p "/policy-audit refunds" --permission-mode default
# (inside the forked Explore sub-agent: 7 tool calls, one of them blocked because it needed permission) → only one table comes back:
# | Refunds over $150 need a human (REFUND_LIMIT = 150.00) | guards.py:5 … | not in policy |
# Most important fix: add the $150 human-approval limit (and the verified-customer rule) to policies/refunds.md.
```
We fix the policy with Claude (the full prompt; the video shows it shortened):
```sh
claude -p "The policy audit found two rules our code enforces but policies/refunds.md doesn't say: refunds over 150 dollars need a person, and refunds are only for the verified customer's own orders. Add them to policies/refunds.md." --permission-mode acceptEdits
```
The `policies.md` rule loads (`path_glob_match: .claude/rules/policies.md <- policies/refunds.md`),
and Claude writes the rules in plain words. It even tried to run `/policy-audit` again by itself, as the rule says.

### Step 12. argument-hint, allowed-tools, and your own variants
- `argument-hint` shows in the `/` menu: `/policy-audit [policy name, like refunds]`. Quote it in YAML.
- **The exam vs today's product:** the exam guide says `allowed-tools` *restricts* a skill's tools. Today's docs say it
  *pre-approves* them: "It does not restrict which tools are available". To restrict, use `disallowed-tools`, or a
  read-only agent like `agent: Explore` (our audit's sub-agent used Bash anyway, read-only). For the exam, use the guide's meaning.
- **Your own variant:** copy the skill to `~/.claude/skills/` with a **new name** (like `policy-audit-short`). With the same
  name, your personal copy would replace the team's `/policy-audit` for you.
- **Skill or CLAUDE.md?** CLAUDE.md: short facts for every session. A skill: a procedure, loaded only when it's used.

Commit the team setup:
```sh
git add . && git commit -m "Team setup: path rules, /check-all, /policy-audit, guard_check.py; refunds policy matches the code"
# 7 files changed, 109 insertions(+)
```

## Part 5. Plan first, or just do it? (3.4)

### Step 13. A one-function fix: just do it
```sh
claude -p "Bug: issue_refund in maple_server.py accepts a refund of 0 dollars or less. Make it return a validation error for any amount that isn't more than 0." --permission-mode acceptEdits
git diff                                     # 3 lines in maple_server.py, 2 new checks in mcp_check.py
uv run mcp_check.py                          # amount 0 → isError: True, validation
git add . && git commit -m 'issue_refund: a refund must be more than $0.00'      # single quotes: in double quotes the shell would replace $0
```

### Step 14. A bigger change: plan mode first
```sh
claude -p "Maple wants every refund to carry a reason code: damaged, late, wrong_item or changed_mind. It has to work in the MCP server, the tool description, the hooks, the handoff tickets, the refunds policy and our checks. Plan this change." --permission-mode plan
# → a plan: one list (REFUND_REASONS), 9 files, design choices, open questions. Nothing changed (git status is clean).
claude -p "Go ahead with the plan. Keep reason as a separate free-text note. For changed_mind, only record the code." --continue --permission-mode acceptEdits
git diff --stat                              # 9 files changed, 110 insertions(+), 40 deletions(-)
claude -p "/check-all" --permission-mode default    # PASS, PASS
git add . && git commit -m "Refund reason codes: damaged, late, wrong_item, changed_mind (planned in plan mode)"
```
`--continue` continues the **most recent** conversation in this folder, so run it right after the plan. To continue a specific one,
use `--resume <session-id>` (our recorded run did). Where the ID comes from: add `--output-format json` to the planning command
and read `session_id` in its output.
Interactive: press **Shift+Tab** until the status bar shows `⏸ plan mode on`, or start a prompt with `/plan`.
Claude reads and plans, but edits nothing until you approve. For big searches, Claude can hand the reading to the
**Explore** sub-agent, which returns a summary instead of filling your conversation.

## Part 6. Practice questions (our own, not from the exam)
The 10 questions are in the video (Part 6), with answers, explanations and a rule to remember for each.

---

## Try it yourself (3 exercises)

**1. A rule for the server.** Add `.claude/rules/mcp-server.md` that loads only for `maple_server.py` and says: "Every
tool returns ok() or fail(); never a bare dict." Prove it loads only when Claude touches that file.
*Hint:* `paths:` with one file; watch `.claude/instructions.log`.

**2. Your own short audit.** Make a personal variant of `/policy-audit` that answers in three lines, without changing the
team's skill.
*Hint:* home folder, new name.

**3. Plan or do?** For each task, decide: plan mode or direct? (a) Fix a typo in `policies/shipping.md`. (b) Move Maple's
data from `maple_data.py` into a SQLite database. (c) Add a fifth reason code, `lost`.

### Solutions
<details><summary>1. A rule for the server</summary>

```markdown
---
paths:
  - "maple_server.py"
---
# Maple's MCP server
- Every tool returns ok(...) or fail(category, retryable, message); never a bare dict.
```
Then `claude -p "What does get_order return for an unknown order? Read maple_server.py." --allowedTools Read` and
`cat .claude/instructions.log`: `path_glob_match: .claude/rules/mcp-server.md <- maple_server.py`. Ask about
`maple_data.py` instead and the rule doesn't load.
</details>

<details><summary>2. Your own short audit</summary>

```sh
mkdir -p ~/.claude/skills/policy-audit-short
cp .claude/skills/policy-audit/SKILL.md ~/.claude/skills/policy-audit-short/SKILL.md
```
In the copy, set `name: policy-audit-short` and change the last paragraph to "Reply in at most three lines." The team's
`/policy-audit` stays the same for everyone, you included.
</details>

<details><summary>3. Plan or do?</summary>

(a) Direct: one line, one file, no design choice. (b) Plan mode: many files, two or more valid designs, and it's hard to
undo. (c) Direct: the plan from step 14 already made it one list (`REFUND_REASONS`); add the code there, then run `/check-all`.
</details>

New words from this episode are in the course [GLOSSARY.md](../GLOSSARY.md); a one-page review is in [cheatsheet.md](cheatsheet.md).

## Next: Episode 6 of 10, Claude Code in CI
Claude Code without a person at the keyboard: `claude -p` in a script, review criteria that cut false alarms, and a
review that checks each file and then the whole change.
