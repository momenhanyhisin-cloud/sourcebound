"""Placeholder contract.

A gap in the source materials is a first-class object, not a missing detail.
Placeholders are declared in ``placeholders.json``; the deliverable must carry a
visible marker for each one; ``release`` refuses to produce an exit code of 0
while any blocking placeholder is unresolved.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

MARKER_PATTERNS = [
    re.compile(r"_{3,}"),
    re.compile(r"\[\s*(?:placeholder|todo|tbd|待补|占位)\s*\]", re.IGNORECASE),
    re.compile(r"\bto\s+be\s+confirmed\b", re.IGNORECASE),
    re.compile(r"\bQR\s+placeholder\b", re.IGNORECASE),
    re.compile(r"\breplace\s+with\s+your\s+own\b", re.IGNORECASE),
]


@dataclass
class Marker:
    marker: str
    line: int
    context: str


def scan(text: str) -> list[Marker]:
    out: list[Marker] = []
    for i, line in enumerate(text.split("\n"), start=1):
        for pattern in MARKER_PATTERNS:
            if pattern.search(line):
                m = pattern.search(line)
                assert m is not None
                out.append(Marker(m.group(0).strip(), i, line.strip()[:160]))
                break
    return out


def load_registry(path: str | Path) -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != "sourcebound/placeholders/1":
        raise ValueError(f"{path}: expected schema 'sourcebound/placeholders/1'")
    items = data.get("placeholders", [])
    for item in items:
        for key in ("id", "marker", "owner_question", "blocking"):
            if key not in item:
                raise ValueError(f"{path}: placeholder entry missing '{key}'")
    return items


def unresolved(registry: list[dict], text: str) -> list[dict]:
    """Declared placeholders that still lack a real value in `text`."""
    out = []
    for item in registry:
        if item.get("resolved"):
            continue
        if not item.get("in_artifact", True):
            out.append({**item, "state": "unresolved"})
            continue
        if item["marker"] not in text:
            # The marker was deleted from the artifact -- worse than unresolved.
            out.append({**item, "state": "marker_missing"})
        else:
            out.append({**item, "state": "unresolved"})
    return out


def release_gate(registry: list[dict], text: str) -> tuple[bool, list[dict]]:
    blockers = [p for p in unresolved(registry, text) if p.get("blocking")]
    return (not blockers), blockers


def render_pending(blockers: list[dict]) -> str:
    if not blockers:
        return "No blocking placeholders. Release is allowed.\n"
    lines = ["Release blocked by the following placeholder(s):", ""]
    for b in blockers:
        lines.append(f"- [{b['id']}] {b['state']}: {b['owner_question']}")
    lines.append("")
    lines.append("Each one needs a value from the owner of the material; none may be guessed.")
    return "\n".join(lines) + "\n"