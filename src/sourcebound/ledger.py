"""Claim ledger: every deliverable sentence must point at a locatable source span.

Status vocabulary (deliberately three values, no more):

* ``verified``    the sentence occurs verbatim in a declared source document
* ``placeholder`` the sentence is a declared gap; it must stay visibly marked
* ``inferred``    author-supplied reasoning with no textual source; never
                  allowed into a deliverable without promotion

Anything that cannot be located at all is written as ``unbound`` -- it is not a
fourth status, it is the absence of a claim, and the linter reports it as a
violation of R01.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

from . import textutil

STATUSES = ("verified", "placeholder", "inferred")


@dataclass
class Claim:
    id: str
    text: str
    status: str
    source_ref: str | None = None
    source_span: dict | None = None
    also_in: list[str] = field(default_factory=list)
    surface: str = "body"
    permitted_in: list[str] = field(default_factory=lambda: ["poster"])

    def as_dict(self) -> dict:
        return asdict(self)


def load_source(path: str | Path) -> tuple[str, str]:
    """Read a source document as normalised text.

    PDFs go through the column-aware reading-order extractor, so a baseline
    can be the approved artwork itself rather than a hand-made text dump.
    Spans of a PDF-backed claim are offsets into that extracted, normalised
    text; re-reading them requires the same extractor (``dual.extract``).
    """
    from . import dual

    raw = dual.extract(path)
    return path.__str__(), textutil.normalize(raw)


def build(
    baseline_path: str,
    source_paths: list[str],
    *,
    min_chars: int = 12,
) -> dict:
    """Build a ledger from an approved baseline document.

    The baseline is the artefact the author has already signed off (for the
    AILEM poster: the A0 print version). Each sentence-sized unit of the
    baseline becomes one claim. Every unit is then searched for in each
    declared source; the baseline itself is listed as ``also_in`` when the unit
    was found there, which is always the case for a baseline-built ledger and
    is recorded so downstream tools know the span is self-referential.
    """
    _, base_norm = load_source(baseline_path)
    sources: dict[str, str] = {}
    for path in source_paths:
        name, norm = load_source(path)
        sources[name] = norm

    claims: list[Claim] = []
    cursor = 0
    for unit in textutil.sentences(base_norm):
        idx = base_norm.find(unit, cursor)
        if idx < 0:
            idx = base_norm.find(unit)
        if idx < 0:
            continue
        cursor = idx + len(unit)
        if len(unit) < min_chars:
            continue
        span = textutil.Span(
            file=baseline_path,
            start=idx,
            end=idx + len(unit),
            line=textutil.line_of(base_norm, idx),
        )
        also: list[str] = []
        for name, norm in sources.items():
            if textutil.locate(unit, norm):
                also.append(name)
        claims.append(
            Claim(
                id=f"clm_{len(claims) + 1:04d}",
                text=unit,
                status="verified",
                source_ref=baseline_path,
                source_span=span.as_dict(),
                also_in=also,
            )
        )
    return {
        "schema": "sourcebound/ledger/1",
        "baseline": baseline_path,
        "sources": [baseline_path, *source_paths],
        "claims": [c.as_dict() for c in claims],
    }


def load(path: str | Path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    validate(data)
    return data


def validate(data: dict) -> None:
    if data.get("schema") != "sourcebound/ledger/1":
        raise ValueError("ledger: unexpected schema tag")
    for claim in data.get("claims", []):
        if claim.get("status") not in STATUSES:
            raise ValueError(f"ledger: claim {claim.get('id')} has status {claim.get('status')!r}")


def index(ledger: dict) -> dict[str, dict]:
    return {c["id"]: c for c in ledger.get("claims", [])}


def coverage(ledger: dict) -> dict:
    """Count claims by status and by whether the highest-priority source saw them."""
    by_status: dict[str, int] = {}
    baseline_only = 0
    for claim in ledger.get("claims", []):
        by_status[claim["status"]] = by_status.get(claim["status"], 0) + 1
        if claim["status"] == "verified" and not claim.get("also_in"):
            baseline_only += 1
    return {
        "total": len(ledger.get("claims", [])),
        "by_status": by_status,
        "baseline_only": baseline_only,
    }


def map_sentence(sentence: str, ledger: dict) -> list[str]:
    """Return claim ids whose text is contained in `sentence` (normalised)."""
    norm = textutil.normalize(sentence)
    hits: list[str] = []
    for claim in ledger.get("claims", []):
        needle = textutil.normalize(claim["text"])
        if needle and needle in norm:
            hits.append(claim["id"])
    return hits