# Cheatsheet: Episode 5, Claude Code for a team (Domain 3, 20%: task statements 3.1–3.4)

**The decision:** where does this instruction belong? And: plan first, or just do it?

| Rule that matters | In one line |
|---|---|
| Team-wide instructions | Project `CLAUDE.md` (or `.claude/CLAUDE.md`), committed: every clone gets it. |
| Only you | `~/.claude/CLAUDE.md` (all your projects) or `CLAUDE.local.md` (this project, git-ignored). Teammates never see them. |
| "A new teammate doesn't get the rule" | The rule is in someone's user-level file. Move it to the project CLAUDE.md and commit. |
| `@path` imports | Keep CLAUDE.md modular; imported files still load at the start (no context saved). |
| Check what loaded | `/memory` (exam) lists and opens memory files; `/context all` shows Memory files in context. |
| Conventions for some files | `.claude/rules/*.md` with `paths:` globs: load only when Claude reads or edits a match. |
| Files spread across folders (tests) | A glob rule (`**/*_check.py`), not a CLAUDE.md in every folder. |
| Team slash command | `.claude/commands/<name>.md` in the repo (personal: `~/.claude/commands/`). Today: merged into skills. |
| Skill | `.claude/skills/<name>/SKILL.md`: loads only when used. CLAUDE.md = always-on facts. |
| Verbose skill | `context: fork`: runs in a sub-agent, only the result comes back (it can't see your chat). |
| `allowed-tools` | Exam: limits a skill's tools. Today's docs: pre-approves them; restrict with `disallowed-tools` or a read-only agent. |
| `argument-hint` | Shows the expected argument in the `/` menu. Quote it in YAML. |
| Personal variant of a team skill | Copy it to `~/.claude/skills/` under a NEW name (same name would replace the team's, for you). |
| Plan mode | Many files, several valid designs, architecture: explore and plan first, then approve. |
| Direct execution | Small, clear, one place (a one-function bug with a stack trace). |
| Plan, then do | Plan mode to investigate and decide; then carry out the approved plan directly. |
| Explore sub-agent | Hands long searches to a read-only sub-agent; a summary comes back, your context stays clean. |
| Must never happen | A hook (episode 4). CLAUDE.md is context, not enforcement. |
