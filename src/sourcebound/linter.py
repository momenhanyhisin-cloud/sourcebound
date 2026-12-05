"""Rule-pack loading and execution."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from . import rules_builtin as rb


class PackError(Exception):
    """A rule pack that cannot be executed as written."""


@dataclass
class Report:
    findings: list[rb.Finding]
    rules_run: list[str]
    rules_manual: dict[str, str]
    rule_pack: str

    @property
    def errors(self) -> list[rb.Finding]:
        return [f for f in self.findings if f.severity == rb.ERROR]

    @property
    def warnings(self) -> list[rb.Finding]:
        return [f for f in self.findings if f.severity == rb.WARN]

    @property
    def ok(self) -> bool:
        return not self.errors

    def exit_code(self) -> int:
        return 0 if self.ok else 1

    def as_dict(self) -> dict:
        return {
            "schema": "sourcebound/lint/1",
            "rule_pack": self.rule_pack,
            "passed": self.ok,
            "summary": {
                "errors": len(self.errors),
                "warnings": len(self.warnings),
                "findings": len(self.findings),
                "rules_run": len(self.rules_run),
                "rules_manual": len(self.rules_manual),
            },
            "findings": [f.as_dict() for f in self.findings],
            "rules_run": self.rules_run,
            "rules_manual": self.rules_manual,
        }


def load_pack(path: str | Path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != "sourcebound/rules/1":
        raise PackError(f"{path}: expected schema 'sourcebound/rules/1'")
    declared = data.get("rules")
    if not isinstance(declared, list) or not declared:
        raise PackError(f"{path}: 'rules' must be a non-empty list of rule identifiers")
    for rule_id in declared:
        if rule_id in rb.MANUAL_RULES:
            continue
        if rule_id not in rb.REGISTRY:
            raise PackError(f"{path}: rule '{rule_id}' is declared but has no implementation")
    # A rule implementation that is present but not declared is a review gap,
    # not an error: it simply does not run.
    return data


def run(ctx: rb.Context, pack: dict) -> Report:
    findings: list[rb.Finding] = []
    ran: list[str] = []
    manual: dict[str, str] = {}
    overrides = pack.get("severity_overrides", {})
    for rule_id in pack["rules"]:
        if rule_id in rb.MANUAL_RULES:
            manual[rule_id] = rb.MANUAL_RULES[rule_id]
            continue
        fresh = rb.REGISTRY[rule_id](ctx)
        for finding in fresh:
            if rule_id in overrides:
                finding.severity = overrides[rule_id]
                finding.message += f" [severity set to {overrides[rule_id]} by the rule pack]"
        findings.extend(fresh)
        ran.append(rule_id)
    order = {rule_id: i for i, rule_id in enumerate(pack["rules"])}
    findings.sort(key=lambda f: (order.get(f.rule, 99), f.location))
    return Report(findings, ran, manual, str(pack.get("name", "unnamed")))


def render_markdown(report: Report, *, title: str = "Fidelity lint report") -> str:
    d = report.as_dict()
    lines = [f"# {title}", ""]
    status = "PASS" if d["passed"] else "FAIL"
    lines.append(f"**Result: {status}**  --  {d['summary']['errors']} error(s), "
                 f"{d['summary']['warnings']} warning(s), {d['summary']['rules_run']} rule(s) executed.")
    lines.append("")
    if d["findings"]:
        lines += ["| Rule | Severity | Where | Message | Excerpt |", "|---|---|---|---|---|"]
        for f in d["findings"]:
            excerpt = (f["excerpt"] or "").replace("|", "\\|")[:90]
            lines.append(
                f"| {f['rule']} | {f['severity']} | {f['location']} | {f['message']} | {excerpt} |"
            )
    else:
        lines.append("No findings.")
    if report.rules_manual:
        lines += ["", "## Not machine-checked", ""]
        for rule_id, note in report.rules_manual.items():
            lines.append(f"- **{rule_id}** -- {note}")
    return "\n".join(lines) + "\n"