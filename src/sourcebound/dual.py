"""Dual-layout consistency.

Two artifacts are supposed to carry the same words in a different arrangement.
This module compares the *multiset* of word tokens, so re-flowing a poster from
A0 to 16:9 is allowed while retyping a phrase is caught. Line-break hyphenation
("code-\\nswitching") is repaired before comparison, because it is a rendering
artefact, not a wording change.
"""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from . import textutil


class InputError(Exception):
    """An artifact could not be read."""


def extract(path: str | Path) -> str:
    p = Path(path)
    if not p.exists():
        raise InputError(f"{p}: file not found")
    if p.suffix.lower() in {".txt", ".md", ".html"}:
        return p.read_text(encoding="utf-8")
    if p.suffix.lower() == ".pdf":
        return extract_pdf_reading_order(p)
    raise InputError(f"{p}: unsupported artifact type")


def extract_pdf_reading_order(path: str | Path) -> str:
    """Extract PDF text column by column, top to bottom.

    ``pdftotext -layout`` preserves the visual grid, which interleaves the
    columns of a three-column poster: a sentence from column 1 is broken by a
    line from column 2. That makes every later check useless. Here the blocks
    are clustered into columns by their horizontal position and each column is
    read top to bottom; full-width blocks (headers, footers) are emitted first
    in their own pass.
    """
    p = Path(path)
    try:
        import pymupdf  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise InputError("reading-order extraction needs pymupdf") from exc
    try:
        doc = pymupdf.open(p)
    except Exception as exc:  # pymupdf raises several unrelated error types
        raise InputError(f"{p}: not a readable PDF ({type(exc).__name__})") from exc
    with doc:
        chunks: list[str] = []
        for page in doc:
            width = page.rect.width
            blocks = [b for b in page.get_text("dict")["blocks"] if b.get("type") == 0]
            spanners, body = [], []
            for b in blocks:
                x0, _, x1, _ = b["bbox"]
                (spanners if (x1 - x0) >= 0.45 * width else body).append(b)
            spanners.sort(key=lambda b: (round(b["bbox"][1]), b["bbox"][0]))
            for b in spanners:
                chunks.append(_block_text(b))
            # Cluster body blocks into columns by centre x, then read each
            # column from top to bottom.
            # Sort by centre x only: in a single-column document every block
            # shares the same centre, and comparing the dicts themselves would
            # raise TypeError. Python's sort is stable, so ties keep page order.
            centres = sorted(
                (((b["bbox"][0] + b["bbox"][2]) / 2, b) for b in body),
                key=lambda cb: cb[0],
            )
            bands: list[list] = []
            for centre, block in centres:
                if bands and centre - bands[-1][-1][0] <= 0.04 * width:
                    bands[-1].append((centre, block))
                else:
                    bands.append([(centre, block)])
            for band in bands:
                for _, block in sorted(band, key=lambda cb: (round(cb[1]["bbox"][1]), cb[1]["bbox"][0])):
                    chunks.append(_block_text(block))
        return "\n\n".join(c for c in chunks if c.strip())


def _block_text(block: dict) -> str:
    lines = []
    for line in block.get("lines", []):
        text = "".join(span["text"] for span in line.get("spans", []))
        if text.strip():
            lines.append(text.strip())
    return " ".join(lines)


def page_geometry(path: str | Path) -> dict:
    """Return page count and page size in millimetres for a PDF."""
    p = Path(path)
    try:
        import pymupdf  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise InputError("page geometry needs pymupdf") from exc
    with pymupdf.open(p) as doc:
        pages = []
        for page in doc:
            rect = page.rect
            pages.append(
                {"width_mm": round(rect.width / 72 * 25.4, 1), "height_mm": round(rect.height / 72 * 25.4, 1)}
            )
        return {"pages": doc.page_count, "sizes": pages}


@dataclass
class Diff:
    missing: dict[str, int]
    extra: dict[str, int]

    @property
    def identical(self) -> bool:
        return not self.missing and not self.extra

    def as_dict(self) -> dict:
        return {
            "identical": self.identical,
            "missing_from_right": dict(sorted(self.missing.items())),
            "extra_in_right": dict(sorted(self.extra.items())),
        }


def compare_texts(left: str, right: str) -> Diff:
    a = textutil.token_multiset(left)
    b = textutil.token_multiset(right)
    missing = {k: a[k] - b.get(k, 0) for k in a if a[k] > b.get(k, 0)}
    extra = {k: b[k] - a.get(k, 0) for k in b if b[k] > a.get(k, 0)}
    return Diff(missing, extra)


def compare_files(left: str | Path, right: str | Path) -> Diff:
    return compare_texts(extract(left), extract(right))


def render(diff: Diff) -> str:
    if diff.identical:
        return "Dual-layout check: token multisets are identical.\n"
    lines = ["Dual-layout check: FAILED", ""]
    if diff.missing:
        lines.append("Missing from the right-hand artifact:")
        lines += [f"  - {tok!r} x{count}" for tok, count in sorted(diff.missing.items())]
    if diff.extra:
        lines.append("Present only in the right-hand artifact:")
        lines += [f"  + {tok!r} x{count}" for tok, count in sorted(diff.extra.items())]
    return "\n".join(lines) + "\n"