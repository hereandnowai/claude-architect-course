# Rules that matter: Episode 6 of 10, Claude Code in CI

One screen to review before the exam (task statements 3.5, 3.6, 4.1, 4.6). Our own summary of the public exam guide.

| Whenever… | …the right answer is |
|---|---|
| Claude Code runs in a pipeline, script or git hook | `claude -p` (`--print`): run once, print, exit. Without it, the job waits for input forever. |
| a program reads Claude's answer | `--output-format json` + `--json-schema '<schema>'` → the data is in `structured_output`. No valid answer (error code, `is_error`, not JSON, no `structured_output`)? **Fail the check.** |
| CI needs the team's review rules, testing standards or fixtures | put them in **CLAUDE.md**: every Claude Code run in the repo reads it, CI too. |
| a review is noisy (style, old code, ideas) | **explicit criteria**: what to report (bugs, security) and what to skip. "Be conservative" / "only high confidence" is not a rule. |
| the same problem gets different severities | define **each severity level with a concrete example**. |
| one category is wrong most of the time and trust is dropping | **switch that category off for now**, improve its rules, then bring it back. |
| Claude wrote the code | a **fresh, independent** Claude run reviews it (no generator reasoning in its context). Not the same session, not "think harder". |
| a pull request touches many files | **per-file passes** (local problems) **+ a cross-file pass** (data flow between files). A bigger context window doesn't fix attention. |
| you must decide which findings a human checks first | ask for a **confidence score per finding** and route by it. |
| the review re-runs after new commits | send the **earlier findings**; ask for **only new or still-open** issues (no duplicate comments). |
| Claude generates tests in CI | give it the **existing tests** (no duplicates) + fixtures/standards in CLAUDE.md. |
| prose instructions are read in different ways | **2–3 concrete input/output examples**; or **tests first**, then share the failures. |
| several problems interact | describe them **together in one detailed message**; independent problems **one at a time**. |
| the domain is new to you | the **interview pattern**: let Claude ask questions before it builds. |

On a Claude plan (no API key): `--bare` (the docs' recommended script mode) needs `ANTHROPIC_API_KEY`, so our script uses
`--setting-sources project --strict-mcp-config --tools …` instead. GitHub Actions: `anthropics/claude-code-action@v1`,
a secret YOU create (`ANTHROPIC_API_KEY`, or `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token` on Pro/Max). Never commit a key.
