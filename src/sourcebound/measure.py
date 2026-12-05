"""Measure a layout spec from a rendered PDF.

Declared specifications rot: someone edits the artwork and the JSON still says
the old numbers. This module reads the artifact and reports what is actually on
the page, so the linter compares the artwork against the rule pack rather than
against a stale copy of itself.

What it measures, and what it does not:

* page size and page count            -- exact
* font sizes                          -- histogram of size -> characters drawn. No role is
                                         assigned automatically: deciding that 27.9pt is "body"
                                         is an editorial judgement, not a measurement
* colours                             -- by characters drawn, with the share of text
* whitespace ratio                    -- share of near-white pixels at 40 dpi
* figures, tables, decorations        -- NOT measured; left for a human, because
                                         guessing them from vector paths would be
                                         exactly the kind of inference this tool refuses
"""

from __future__ import annotations

import json
from pathlib import Path


class MeasureError(Exception):
    pass


def _hex_colour(value: int) -> str:
    return "#%06X" % (value & 0xFFFFFF)


def measure_pdf(path: str | Path, *, format_name: str, whitespace_dpi: int = 40) -> dict:
    try:
        import pymupdf  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise MeasureError("measuring needs pymupdf") from exc
    p = Path(path)
    if not p.exists():
        raise MeasureError(f"{p}: file not found")

    with pymupdf.open(p) as doc:
        if doc.page_count != 1:
            raise MeasureError(f"{p}: expected one page, found {doc.page_count}")
        page = doc[0]
        width_mm = round(page.rect.width / 72 * 25.4, 1)
        height_mm = round(page.rect.height / 72 * 25.4, 1)

        size_chars: dict[float, int] = {}
        colour_chars: dict[str, int] = {}
        for block in page.get_text("dict")["blocks"]:
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    text = span["text"].strip()
                    if not text:
                        continue
                    size = round(span["size"], 1)
                    size_chars[size] = size_chars.get(size, 0) + len(text)
                    colour = _hex_colour(span["color"])
                    colour_chars[colour] = colour_chars.get(colour, 0) + len(text)

        pix = page.get_pixmap(dpi=whitespace_dpi)
        samples = pix.samples
        total = pix.width * pix.height
        white = 0
        step = pix.n
        for i in range(0, len(samples), step):
            if samples[i] > 245 and samples[i + 1] > 245 and samples[i + 2] > 245:
                white += 1
        whitespace = round(white / total, 3) if total else 0.0

    histogram = [
        {"pt": pt, "chars": chars}
        for pt, chars in sorted(size_chars.items(), key=lambda kv: -kv[0])
    ]

    return {
        "schema": "sourcebound/layout/1",
        "format": format_name,
        "artifact": p.name,
        "page": {"format": format_name, "width_mm": width_mm, "height_mm": height_mm, "pages": 1},
        "font_sizes_pt": histogram,
        "colours_by_usage": [
            {"colour": c, "share": round(n / max(sum(colour_chars.values()), 1), 3)}
            for c, n in sorted(colour_chars.items(), key=lambda kv: -kv[1])
        ],
        "whitespace_ratio": whitespace,
        "figures": [],
        "decor": {},
        "provenance": (
            f"measured from {p.name} on page 1 at {whitespace_dpi} dpi; font sizes are reported as a "
            "histogram (pt -> characters) and roles stay a design decision; figures and decorative "
            "elements are not measured and must be declared by hand"
        ),
    }


def write(spec: dict, out: str | Path) -> str:
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return str(path)