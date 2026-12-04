# Maple & Co. support agent

A support agent for Maple & Co., a made-up outdoor-gear shop. Python 3.12, managed with uv.

## Commands
- Run any script: `uv run <file>.py`
- Test the MCP server with no AI: `export MAPLE_API_KEY=maple-demo-key`, then `uv run mcp_check.py`
- Test the extraction rules with no AI: `uv run extraction_check.py`

## Team rules
- Each tool description lives once, in maple_tools.py. Reuse it; never write a second copy.
- Tool errors use fail(category, retryable, message) in maple_server.py.
- A rule that money depends on is a hook in guards.py, never just a sentence in a prompt.
- All customer data is made up. Never add real names, emails or card numbers.
- A value that isn't on a return form is null or unclear, never a guess.
- Write money with two decimals and a dollar sign, like $89.00.

## Maple's policies
@policies/refunds.md
@policies/returns.md

## Code review rules
Our CI review follows these. Report only two kinds of problems, and only in lines this change adds or changes:
- **bug**: the code does the wrong thing: a wrong amount, a broken rule from `policies/`, a crash,
  or data that no longer matches between files. A comment that says the opposite of what the code does counts too.
- **security**: a secret in code or in logs, or customer input used without a check.

Never report:
- style: names, formatting, import order, `== True`, missing docstrings or type hints
- problems that were already there before this change
- ideas for new features, tests or docs

Severity, with an example for each level:
- **high**: money or a secret is at risk, or a tool crashes. Example: a refund bigger than the order total is recorded.
- **medium**: a customer gets a wrong answer, but no money moves. Example: the wrong arrival day is shown.
- **low**: anything else in the two categories. Example: a docstring that promises a limit the code doesn't have.
