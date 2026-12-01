# Claude Certified Architect – Foundations, Episode 6 of 10: Claude Code in CI

**HERE AND NOW AI** · *AI is Good*

Episode 6 of our **Claude Certified Architect – Foundations** exam-prep course on the
[HERE AND NOW AI YouTube channel](https://youtube.com/@hereandnow_ai).
We continue the project from [episode 5](../05-claude-code-team/): Maple & Co.'s support agent, for a made-up outdoor-gear
shop. Today Ethan opens a pull request, and Claude Code reviews it **with nobody at the keyboard**: in a script, with
review rules the team wrote down, before the code can be pushed.

- **`claude -p`**: Claude Code runs once, prints, exits. **`--output-format json`** and **`--json-schema`**: findings a script can read.
- **Explicit review rules in CLAUDE.md**: what to report (bugs, security), what to skip (style, old code), severity with examples.
- **A fresh reviewer**, never the session that wrote the code. **Per-file passes + a cross-file pass.**
- **`ci_review.py`**: comments with file and line, confidence routing, an exit code that fails the check, and re-runs
  that report only what's new or still open. A **git pre-push hook** runs it before every push.
- **Iterating with Claude**: three concrete examples first (`refund_check.py`), one message for problems that interact.

Exam coverage: Domain 3 (20%) task statements **3.5, 3.6** · Domain 4 (20%) task statements **4.1, 4.6**. Scenario 5 of
the exam: "Claude Code for Continuous Integration".

> Independent course: not affiliated with or endorsed by Anthropic. Claude is a trademark of Anthropic, PBC.
> We never use real exam questions (candidates sign a confidentiality agreement); all practice questions are our own.

**The question of this episode:** *will developers trust this review?*

| Choice | What we measured (real runs, see output.txt) | Trusted answer |
|---|---|---|
| Vague prompt or explicit rules? | "Review this pull request." → 13 items as free text, the four serious bugs among them | explicit rules in CLAUDE.md + a JSON schema → 4 findings, all real |
| One pass or two kinds of passes? | the per-file passes missed the crash (a field renamed in one file, read in another) | per-file passes + a cross-file pass |
| The same session or a fresh reviewer? | the writer's review: "The task asked for no limit", two policy breaks rated medium | a fresh run that gets the diff and the rules, and none of the conversation |

**7 parts, 16 steps.** Tick each one as you go.

| Part | Step | |
|---|---|---|
| 1. Pick up where we left off | 1. What episodes 4 and 5 built · 2. Open the project, check it still runs | ☐ ☐ |
| 2. Claude Code with nobody at the keyboard (3.6) | 3. `claude -p` · 4. JSON output · 5. A JSON schema | ☐ ☐ ☐ |
| 3. A review prompt developers trust (4.1) | 6. Ethan's pull request · 7. A vague prompt · 8. Explicit rules in CLAUDE.md | ☐ ☐ ☐ |
| 4. Fresh eyes, two kinds of passes (4.6) | 9. Same session or a fresh reviewer? · 10. Per-file + cross-file passes | ☐ ☐ |
| 5. Our CI review script (3.6) | 11. `ci_review.py` · 12. A git hook · 13. GitHub Actions | ☐ ☐ ☐ |
| 6. Fix it, then review again (3.5) | 14. Tests first · 15. One message for problems that interact · 16. Review again | ☐ ☐ ☐ |
| 7. Exam lens + practice | 10 practice questions (in the video) + [cheatsheet.md](cheatsheet.md) | |

You need episode 1's setup (uv, VS Code, Claude Code signed in with a paid Claude plan) and git (episode 5). Nothing new to
install. For the optional GitHub part: a GitHub account and the [GitHub CLI](https://cli.github.com). Official links:
[git](https://git-scm.com/downloads) · [uv](https://docs.astral.sh/uv/getting-started/installation/) ·
[VS Code](https://code.visualstudio.com/download) · [Claude Code](https://code.claude.com/docs/en/setup).

---

## Background the exam takes for granted (1 minute)
- **A diff** is the difference between two versions of the code: lines with `-` (red) were removed, lines with `+` (green) added.
- **A pull request** is a request to merge your branch into the main code: a page where teammates read the diff and comment on lines.
- **CI (continuous integration)**: on every push, a robot runs the team's checks (tests, a linter, today a Claude review).
  If a check fails, the change waits.

## Part 1. Pick up where we left off
### Step 1. What episodes 4 and 5 built
Episode 4: hooks that block refunds over $150.00, a customer check before money moves, a cleaning hook, a handoff to a
human, the same refund rule inside Claude Code (`.claude/settings.json`). Episode 5: the team's CLAUDE.md, personal notes in
CLAUDE.local.md, path rules, `/check-all` and `/policy-audit`, plan mode, and a git repository with commits.

> **Added after the video:** `on_failure="block"` in `agent_hooks.py` and `"onFailure": "block"` in `.claude/settings.json`: if a
> hook crashes, the refund is blocked. Why, and how we tested it: [episode 4's README](../04-hooks/README.md).

### Step 2. Open the project, check it still runs
VS Code → **File → Open Folder** → Desktop → `claude-architect-course` → **Open**. **Terminal → New Terminal**.
```sh
export MAPLE_API_KEY=maple-demo-key        # Windows PowerShell: $env:MAPLE_API_KEY="maple-demo-key"
uv run mcp_check.py                        # no AI: tools, structured errors, the refund rule
git status                                 # On branch main · nothing to commit, working tree clean
```
Starting from the repo instead? `git clone https://github.com/hereandnowai/claude-architect-course`, open the
`06-claude-code-ci` folder in VS Code, run `uv sync`, then `git init -b main`, `git add -A`, `git commit -m "Start"`.
(Our folder holds the END of this episode; to follow along from the start, use episode 5's folder.)

## Part 2. Claude Code with nobody at the keyboard (3.6)
### Step 3. `claude -p`
```sh
claude -p "In one sentence, what does maple_server.py do?"
```
Without `-p`, Claude Code opens a chat and waits for you. A CI job has nobody to type, so it would wait forever.

### Step 4. JSON output
```sh
claude -p "In one sentence, what does maple_server.py do?" --output-format json
# {"type": "result", "subtype": "success", "is_error": false, "num_turns": 2, "session_id": "…", "result": "…", …}
```

### Step 5. A JSON schema → `review/findings.schema.json` (new file)
```sh
claude -p "List the tools in maple_server.py." --output-format json \
  --json-schema '{"type":"object","properties":{"tools":{"type":"array","items":{"type":"string"}}},"required":["tools"]}'
# "structured_output": {"tools": ["get_order", "get_shipment", "find_customer", "issue_refund", "hand_to_human"]}
```
Our findings schema: `file`, `line`, `category` (bug | security), `severity` (high | medium | low), `issue`, `fix`,
`confidence` (0–1), and an optional `earlier` (used for re-runs). If a run ends without valid structured output, the JSON
has no `structured_output` field: check before you use it (our script does, in step 11).

**On a Claude plan:** the docs recommend `--bare` for scripts, but bare mode never reads your plan login (it needs
`ANTHROPIC_API_KEY`). We use `--setting-sources project --strict-mcp-config` instead: only this repository's settings and
none of your personal connectors, like a CI machine. Apps that other people use need an API key, not a personal plan.

## Part 3. A review prompt developers trust (4.1)
### Step 6. Ethan's pull request
Copy `pr/gift-card-refunds.patch` from our repository into your project's `pr/` folder, then:
```sh
git switch -c gift-cards
git apply pr/gift-card-refunds.patch
git commit -am "Gift-card refunds (10% extra)"
git diff main --stat          # 5 files changed, 29 insertions(+), 14 deletions(-)
```
It has three planted problems: gift-card refunds skip the price limit, a debug line prints `MAPLE_API_KEY`, and `price` is
renamed `total` in maple_data.py while maple_server.py still reads `order["price"]` (KeyError).

### Step 7. A vague prompt
```sh
git diff main | claude -p "Review this pull request." --setting-sources project --strict-mcp-config
```
Our run: all three planted problems, plus a fourth real one (the 10% bonus slips past episode 4's $150.00 approval
limit), plus 9 more items: 13 would-be comments. "Be conservative: only report high-confidence findings" gave 5 items,
still free text.

### Step 8. Explicit rules → `CLAUDE.md` (edited: a "Code review rules" section)
What to report (bug, security, only in changed lines), what never to report (style, old problems, ideas), and severity
with an example for each level. Then:
```sh
git diff main | claude -p "Review the pull request diff on stdin. Follow the code review rules in CLAUDE.md." \
  --setting-sources project --strict-mcp-config --output-format json --json-schema "$(cat review/findings.schema.json)"
```
Our run: 4 findings, all real, all high (the key in the logs, the renamed field, no limit for gift cards, the bonus past
the approval limit).

## Part 4. Fresh eyes, two kinds of passes (4.6)
### Step 9. The same session, or a fresh reviewer?
Our experiment (output.txt, step 9): Claude wrote a gift-card change after we said "gift cards don't need the price limit".
It warned us. Reviewing its own change in the same session, it found 4 problems but wrote "The task asked for no limit"
and rated two policy breaks medium. A fresh run that got the diff and the rules, and none of that conversation, found 3, all high. In CI, the reviewer
is always a new run.

### Step 10. Per-file passes + a cross-file pass
Pass 1: each changed file on its own, no tools. Pass 2: all files together, with Read, Grep and Glob. In our run the
per-file passes found the missing limit and the key; only the cross-file pass found the crash.

## Part 5. Our CI review script (3.6)
### Step 11. `ci_review.py` (new file)
```sh
uv run ci_review.py           # [base branch, default main]
# 3 comment(s) for the pull request: F1 … F2 … F4 …
# 2 finding(s) for a person to check first (confidence below 0.8)
# CHECK FAILED: fix the high-severity findings first.     (exit code 1)
```
It writes `review/comments.json` (path, line, body: the shape of inline pull-request comments) and
`review/last-findings.json` (for the next run). Both are git-ignored. Findings below confidence 0.8 go to a person and
never block; a sure, high-severity finding fails the check.

**A broken review never passes.** If `claude` ends with an error code, answers something that isn't JSON, reports `is_error`, or
returns no `structured_output`, the script prints `REVIEW STOPPED: …` and exits with code 1. We tested all four with a small
stand-in script instead of Claude (the last part of output.txt). Add these two lines to `.gitignore`:
```
review/last-findings.json
review/comments.json
```

### Step 12. A git hook → `.githooks/pre-push` (new file)
```sh
chmod +x .githooks/pre-push                # macOS/Linux: make the hook executable, or Git ignores it
git init --bare ../maple-team.git          # a stand-in for the team's shared repository
git remote add origin ../maple-team.git
git push origin main
git config core.hooksPath .githooks        # use our hooks folder
git push -u origin gift-cards              # no-AI checks, then the review: the push is blocked
```
A hook file that isn't executable is skipped on macOS/Linux (Git prints a hint, and the push goes through unchecked), so don't
forget `chmod +x` (the file in our repo already has it). On Windows, Git for Windows runs the hook with its own shell.

### Step 13. GitHub Actions (what YOU set up)
We don't run this on screen: it needs a secret that only you should create. From
[the official docs](https://code.claude.com/docs/en/github-actions):
1. Put the project on GitHub.
2. Install the Claude GitHub App on the repository (or run `/install-github-app` inside Claude Code).
3. Add a repository secret: `ANTHROPIC_API_KEY` (from the Claude Console) or `CLAUDE_CODE_OAUTH_TOKEN` (made with
   `claude setup-token`, on Pro, Max, Team or Enterprise plans).
4. Copy a workflow that uses `anthropics/claude-code-action@v1` into `.github/workflows/`.

Never commit a key or token. The action reads your CLAUDE.md, so today's review rules work there too.

## Part 6. Fix it, then review again (3.5)
### Step 14. Tests first → `refund_check.py` (new file)
```sh
uv run refund_check.py       # 1 of 3 examples pass: a $132.00 gift card on an $89.00 order; KeyError: 'price'
git add refund_check.py && git commit -m "Tests first: three refund examples"
```
### Step 15. One message for problems that interact
```sh
claude -p "Make refund_check.py pass. Don't change refund_check.py, and only change maple_data.py and maple_server.py.
Here is its output now: … Both failures are about the same rule (a refund is never more than the order's total) and the
renamed field (price is now total), so fix them together, in one change. Run the check when you're done." \
  --setting-sources project --strict-mcp-config --allowedTools "Read,Edit,Bash(uv run refund_check.py)"
```
Then, separately: delete the debug line in maple_server.py, and write Sophia's decision into `policies/refunds.md`
("Every limit in this policy applies to the refund; the 10% extra comes on top."). Commit the three files.

### Step 16. Review again: only new or still open
```sh
git push -u origin gift-cards
# fixed since the last run: F1, F4, F2, F3, F6, F7 · 0 comments · CHECK PASSED · the push goes through
```
When you're done, put the CI setup (CLAUDE.md, review/, ci_review.py, .githooks/, .gitignore) on `main` in its own commit.

## Part 7. Practice questions (our own, not from the exam)
The 10 questions are in the video (Part 7), with answers, explanations and a rule to remember for each.

---

## Try it yourself (3 exercises)

**1. A category that cries wolf.** Add `"style"` to the category list in the schema and a line "style: names and
formatting" to the review rules. Run `uv run ci_review.py` on the gift-cards branch and count the comments. Then switch the
category off again.
*Hint:* the enum in `review/findings.schema.json`, and the "Never report" list in CLAUDE.md.

**2. Make the cross-file pass earn its keep.** On a new branch, rename the key `"orders"` to `"order_ids"` in `CUSTOMERS`
(maple_data.py) and nothing else. Commit, run `uv run ci_review.py`. Which pass finds what breaks?
*Hint:* who reads a customer's `"orders"`? Run `grep -n orders guards.py` first.

**3. A fourth example.** Add an example to `refund_check.py`: a gift-card refund of $0.00 must be refused. Run it. Then ask
Claude, in one message, to make it pass without changing the check.
*Hint:* the server already refuses zero; `shop.issue_refund` doesn't.

### Solutions
<details><summary>1. A category that cries wolf</summary>

Expect extra comments about things like `== True` or the `amt` name next to the real ones (we didn't run this exercise
ourselves, to save plan usage: count yours). Low-value comments are what make developers stop reading. Remove `style`
from the enum and the rules again. (Exam: switch off a high false-positive category while you improve it.)
</details>

<details><summary>2. Make the cross-file pass earn its keep</summary>

maple_data.py looks fine on its own: a key has a new name. But episode 4's hooks in guards.py still read
`found['orders']` and `verified.get("orders", [])`, so the "verified first" hook would treat every order as someone else's
and block every refund. Only a pass that reads both files can see that; it's a problem *between* files. (Not run by us;
compare with step 10, where the cross-file pass found the renamed `price`.)
</details>

<details><summary>3. A fourth example</summary>

```python
    ("gift card, $0.00: refused", through_shop,
     dict(order_id="A1003", amount=0, reason_code="changed_mind", reason="changed mind", to_gift_card=True),
     {"isError": True}),
```
`uv run refund_check.py` → 3 of 4 pass. Then: `claude -p "Make refund_check.py pass. Don't change it. Here is its
output: … Only change maple_data.py." --allowedTools "Read,Edit,Bash(uv run refund_check.py)"`. Expect a check like
`if not amount > 0` in `shop.issue_refund`, the same rule the server already has.
</details>

New words from this episode are in the course [GLOSSARY.md](../GLOSSARY.md); a one-page review is in [cheatsheet.md](cheatsheet.md).
Every real output is in [output.txt](output.txt).

## Next: Episode 7 of 10, structured data extraction
Maple's return forms become clean, checked data: a JSON schema, fields that may be empty instead of made-up values, and a
retry when the data doesn't pass.
