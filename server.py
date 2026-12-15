"""finance-copy-mcp: an MCP server that checks finance, accounting and payroll
UI copy for term drift, risky promises and audience fit.

Run it with `python server.py` (stdio). Point RULES_DIR at another folder to
use a different set of rules.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

try:  # mcp 2.x
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as MCPServer

from copycheck import Rules, check_copy, check_terms, lookup
from dataclasses import asdict

RULES_DIR = Path(os.environ.get("RULES_DIR") or Path(__file__).parent / "rules")
AUDIENCES = "cfo, accountant_auditor, small_finance_team, payroll_hrms"

mcp = MCPServer(
    "finance-copy",
    instructions=(
        "Checks finance, accounting and payroll UI copy for exact terms, risky "
        "promises and audience fit. It is not legal, tax or accounting advice: "
        "pass its domain questions to a finance, product or legal lead before shipping."
    ),
)


def rules() -> Rules:
    return Rules(RULES_DIR)


def domain_questions(findings: list[dict[str, Any]]) -> list[str]:
    """Turn findings into the questions to ask a PM, accountant or legal lead."""
    questions: list[str] = []
    for f in findings:
        if f["rule"].startswith("claim:"):
            questions.append(f"Can someone confirm “{f['found']}” is true in every case? ({f['message']})")
        elif f["severity"] == "check" and f["rule"].startswith("glossary:"):
            questions.append(f"Is “{f['found']}” the exact term or state for this screen?")
    return list(dict.fromkeys(questions))


@mcp.resource("finance://glossary", mime_type="application/json")
def glossary() -> str:
    """Finance terms: plain meaning, what not to confuse them with, and the copy rule."""
    return json.dumps(rules().glossary, indent=2, ensure_ascii=False)


@mcp.resource("finance://audiences", mime_type="application/json")
def audiences() -> str:
    """How copy changes for a CFO, an accountant, a small finance team or payroll users."""
    return json.dumps(rules().audiences, indent=2, ensure_ascii=False)


@mcp.resource("finance://voice-and-patterns", mime_type="text/markdown")
def voice_and_patterns() -> str:
    """Voice and tone, plus the rules for each UI surface."""
    r = rules()
    return r.voice + "\n\n## UI surfaces\n\n```json\n" + json.dumps(r.patterns, indent=2, ensure_ascii=False) + "\n```"


@mcp.prompt()
def review_finance_copy(copy: str, surface: str = "any", audience: str = "small_finance_team") -> str:
    """Review one piece of finance UI copy for a given audience."""
    return (
        f"Review this {surface.replace('_', ' ')} copy for the {audience.replace('_', ' ')} audience:\n\n"
        f"“{copy}”\n\nCall audit_microcopy first. Then reply with: the verdict; each flag in one "
        "line; two rewrites that use the approved glossary terms; and the domain questions to ask "
        "before shipping. Don't present anything as legal, tax or accounting advice."
    )


@mcp.tool()
def audit_microcopy(copy: str, surface: str = "any", audience: str = "") -> dict[str, Any]:
    """Check finance UI copy: term drift, risky promises, surface rules and audience fit.

    surface: primary_button, destructive_modal, status_badge, table_header,
    helper_text, error_message, empty_state, banner, confirmation, or any.
    audience: optional, one of cfo, accountant_auditor, small_finance_team, payroll_hrms.
    Returns a verdict, findings, the audience rule and questions to ask a finance or legal lead.
    """
    report = check_copy(copy, rules(), surface=surface, audience=audience or None)
    report["domain_questions"] = domain_questions(report["findings"])
    return report


@mcp.tool()
def check_term_usage(text: str) -> dict[str, Any]:
    """Scan any text (a string, a paragraph, a whole page) for glossary drift and risky claims only."""
    findings = [asdict(f) for f in check_terms(text, rules())]
    return {"findings": findings, "domain_questions": domain_questions(findings)}


@mcp.tool()
def audit_strings(strings: list[dict[str, str]]) -> dict[str, Any]:
    """Check a batch of UI strings, e.g. from a spreadsheet export.

    strings: a list of {"copy": "...", "surface": "..."} items.
    Returns one row per string with its verdict, plus totals.
    """
    r = rules()
    rows = []
    for s in strings:
        rep = check_copy(s.get("copy", ""), r, surface=s.get("surface") or "any")
        rows.append({"copy": rep["copy"], "surface": rep["surface"], "verdict": rep["verdict"],
                     "flags": [f"{f['found']}: {f['message']}" for f in rep["findings"]]})
    totals = {v: sum(1 for row in rows if row["verdict"] == v) for v in ("pass", "check", "fix")}
    return {"totals": totals, "rows": rows}


@mcp.tool()
def lookup_rule(topic_or_term: str) -> dict[str, Any]:
    """Find every glossary term, claim, surface rule and audience rule that mentions a word or topic."""
    return lookup(topic_or_term, rules())


if __name__ == "__main__":
    mcp.run()
