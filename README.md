# finance-copy-mcp

**finance-copy-mcp is an MCP server that checks finance, accounting and payroll UI copy for the wrong term, promises the product can't keep, and the wrong level of detail for the reader.**

![finance-copy-mcp checking finance UI copy and flagging "guaranteed", "instantly" and "GAAP compliant"](docs/demo.gif)

In finance software, one loose word costs trust. "Done" hides items that still need posting. "Reconciled" means something exact to an accountant. "Instant" and "audit-ready" are promises someone has to stand behind. This server gives your AI assistant a finance glossary and a set of copy rules, so it catches those before they ship and tells you which questions to ask your finance or legal lead.

```text
You:     Check this confirmation for a CFO: "Your transfer is guaranteed to arrive instantly!"
Claude:  Fix. Three problems:
         - "guaranteed" promises an outcome the product can't control. Needs sign-off.
         - "instantly": transfers rarely complete instantly in every case. Give the real timing.
         - No exclamation marks.
         Ask before shipping: can someone confirm "instant" is true in every case?
         Try: "Transfer sent. It usually arrives within 1 business day."
```

> Not legal, tax or accounting advice. Rules marked "Starter rule" need review by a finance lead before you rely on them.

## What it gives your assistant

| Kind | Name | What it does |
|---|---|---|
| Tool | `audit_microcopy` | Checks one string for its surface (button, status badge, table header, modal, banner and more) and, optionally, its audience. Returns `pass`, `check` or `fix`, one line per flag, and the questions to ask a finance or legal lead. |
| Tool | `check_term_usage` | Scans any text, from a label to a whole page, for glossary drift and risky claims. |
| Tool | `audit_strings` | Checks a batch of strings at once, such as an export from your design file or codebase. |
| Tool | `lookup_rule` | Finds every term, claim and rule that mentions a word, like "reconcile" or "fee". |
| Resource | `finance://glossary` | 18 finance terms: plain meaning, what not to confuse it with, and the copy rule. |
| Resource | `finance://audiences` | How copy changes for a CFO, an accountant or auditor, a small finance team, and payroll users. |
| Resource | `finance://voice-and-patterns` | Voice and tone, plus the rules for each UI surface. |
| Prompt | `review_finance_copy` | A ready-made review: runs the audit, then writes two rewrites in the approved terms. |

## Try it in two minutes

You need Python 3.10 or newer.

```bash
git clone https://github.com/naimanaima1/finance-copy-mcp
cd finance-copy-mcp
pip install mcp
python scripts/check_strings.py examples/sample-strings.json
```

That last line checks 11 sample strings with no AI at all, so you can see the rules working.

## Connect it to Claude Desktop

Add this to `claude_desktop_config.json` (Settings, Developer, Edit config), with the full path to your copy:

```json
{
  "mcpServers": {
    "finance-copy": {
      "command": "python",
      "args": ["/full/path/to/finance-copy-mcp/server.py"]
    }
  }
}
```

On Windows, write the path with forward slashes (or doubled backslashes), and give the full path to Python if Claude Desktop can't find it. Run `where python` in Command Prompt to get it:

```json
{
  "mcpServers": {
    "finance-copy": {
      "command": "C:/Users/you/AppData/Local/Programs/Python/Python312/python.exe",
      "args": ["C:/Users/you/finance-copy-mcp/server.py"]
    }
  }
}
```

On a Mac, if the server doesn't start, use the full path from `which python3` as the command.

Restart Claude Desktop, then ask: *"Audit this status badge with finance-copy for an accountant: Done."*

## Make the rules yours

Everything the checker knows is in plain files in `rules/`. Edit them and the next check uses them; there's nothing to restart.

| File | What's in it |
|---|---|
| `glossary.json` | Each term's preferred wording, plain meaning, what not to confuse it with, words to avoid, and words to double-check. |
| `claims.json` | Promises that need sign-off before they ship, and who signs off. |
| `audiences.json` | What each reader needs from the copy. |
| `ui-patterns.json` | Word and character limits, and banned words, per surface. |
| `voice-and-tone.md` | How the product sounds. |

To use a different folder, set `RULES_DIR=/path/to/rules`.

## Check strings in CI

`scripts/check_strings.py` reads JSON or CSV (`copy` and `surface` columns), prints a verdict per row, and exits with 1 if anything needs fixing, so it can fail a build.

## How it's built

- `copycheck.py` is the rule engine. It's plain Python with no AI, so results are the same every time and easy to test.
- `server.py` exposes the engine over MCP with the official Python SDK, over stdio.
- `tests/` checks every sample string gets its expected verdict and every glossary entry is complete. Run `pytest`.

It shares its engine with [ux-copy-mcp](https://github.com/naimanaima1/ux-copy-mcp), which checks general UI copy.

## License

MIT. See [LICENSE](LICENSE).
