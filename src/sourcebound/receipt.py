"""Provenance receipt: a machine-readable + printable record of what was checked.

The receipt is not a certificate of truth. It states, per claim, where the text
was found, what was linted, what remains a declared gap, and which hash of the
inputs the result belongs to.
"""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path

from . import textutil


def _row(cells: list[str]) -> str:
    return "<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in cells) + "</tr>"


def build(
    *,
    ledger: dict,
    lint: dict,
    placeholders: list[dict] | None = None,
    dual: dict | None = None,
    artifacts: list[tuple[str, str]] | None = None,
    disclosure: str | None = None,
    title: str = "Provenance receipt",
) -> str:
    placeholders = placeholders or []
    artifacts = artifacts or []
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    claims = ledger.get("claims", [])
    verified = [c for c in claims if c["status"] == "verified"]
    baseline_only = [c for c in verified if not c.get("also_in")]
    summary = lint.get("summary", {})

    parts = [
        "<!doctype html>",
        '<html lang="en"><head><meta charset="utf-8">',
        f"<title>{html.escape(title)}</title>",
        "<style>",
        "body{font:14px/1.5 -apple-system,Segoe UI,Roboto,sans-serif;max-width:60em;margin:2em auto;padding:0 1em;color:#1A1A1A}",
        "h1{font-size:1.6em;border-bottom:3px solid #1B3A6B;padding-bottom:.3em}",
        "h2{font-size:1.15em;margin-top:2em;color:#1B3A6B}",
        "table{border-collapse:collapse;width:100%;margin:.6em 0}",
        "td,th{border:1px solid #ddd;padding:.35em .5em;text-align:left;vertical-align:top;font-size:.92em}",
        "th{background:#1B3A6B;color:#fff;font-weight:600}",
        ".badge{display:inline-block;padding:.15em .5em;border-radius:3px;font-size:.85em;font-weight:600}",
        ".pass{background:#e7f5ec;color:#1a6b3a}.fail{background:#fdecea;color:#a12b1e}",
        ".amber{color:#D97706;font-weight:600}",
        "code{background:#f5f5f5;padding:.1em .3em;border-radius:2px}",
        "</style></head><body>",
        f"<h1>{html.escape(title)}</h1>",
        f"<p>Generated {stamp} by <code>sourcebound</code>. This record documents checks that were run; "
        "it is not a claim that the content is true, complete or approved by any third party.</p>",
        "<h2>1. Inputs</h2>",
        "<table><tr><th>Artifact</th><th>SHA-256</th></tr>",
    ]
    for name, digest_hex in artifacts:
        parts.append(_row([name, digest_hex]))
    parts.append("</table>")

    verdict = (
        '<span class="badge pass">PASS</span>'
        if lint.get("passed")
        else '<span class="badge fail">FAIL</span>'
    )
    pack_name = html.escape(str(lint.get("rule_pack", "")))
    parts += [
        "<h2>2. Lint result</h2>",
        f"<p>Rule pack <code>{pack_name}</code> -- {verdict} "
        f"{summary.get('errors', 0)} error(s), {summary.get('warnings', 0)} warning(s), "
        f"{summary.get('rules_run', 0)} rule(s) executed, "
        f"{summary.get('rules_manual', 0)} rule(s) left to a human.</p>",
    ]
    findings = lint.get("findings", [])
    if findings:
        parts.append("<table><tr><th>Rule</th><th>Severity</th><th>Where</th><th>Message</th></tr>")
        for f in findings[:40]:
            parts.append(_row([f["rule"], f["severity"], f["location"], f["message"]]))
        parts.append("</table>")

    parts += [
        "<h2>3. Claim ledger</h2>",
        f"<p>{len(claims)} claim(s): {len(verified)} verified, "
        f"{len(baseline_only)} verified only against the baseline, "
        f"{len([c for c in claims if c['status'] == 'placeholder'])} placeholder, "
        f"{len([c for c in claims if c['status'] == 'inferred'])} inferred.</p>",
        "<table><tr><th>id</th><th>text</th><th>source</th><th>line</th><th>also in</th></tr>",
    ]
    for c in claims:
        span = c.get("source_span") or {}
        parts.append(
            _row([c["id"], c["text"], span.get("file", ""), span.get("line", ""), ", ".join(c.get("also_in", []))])
        )
    parts.append("</table>")

    if dual is not None:
        dual_text = "Tokens identical." if dual.get("identical") else "Token multisets differ."
        parts += [
            "<h2>4. Dual-layout consistency</h2>",
            f"<p>{dual_text}</p>",
        ]

    parts += ["<h2>5. Open gaps</h2>"]
    if placeholders:
        parts.append("<table><tr><th>id</th><th>state</th><th>what is missing</th><th>blocking</th></tr>")
        for p in placeholders:
            parts.append(_row([p.get("id", ""), p.get("state", ""), p.get("owner_question", ""), p.get("blocking", "")]))
        parts.append("</table>")
    else:
        parts.append("<p>None declared.</p>")

    default_disclosure = (
        "Facts and conclusions are the author's own research; AI assisted with layout and "
        "wording organisation only."
    )
    parts += [
        "<h2>6. AI-use disclosure</h2>",
        f"<p>{html.escape(disclosure or default_disclosure)}</p>",
        "</body></html>",
    ]
    return "\n".join(parts)


def digest(path: str | Path) -> str:
    return textutil.sha256_text(Path(path).read_text(encoding="utf-8", errors="replace"))


def write(html_text: str, out: str | Path) -> str:
    p = Path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html_text, encoding="utf-8")
    return str(p)