"""Text normalisation helpers shared by the ledger, linter and layout checks.

Design note: normalisation never changes meaning, it only folds typographic
variants (smart quotes, en/em dashes, NBSP) and whitespace so that a sentence
copied out of a PDF can still be located in the plain-text source it came from.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

# Characters that PDF extraction produces but that authors never intend as
# distinct content. Folded to ASCII before any comparison.
_FOLD = {
    "\u2018": "'",
    "\u2019": "'",
    "\u201a": "'",
    "\u201b": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u201e": '"',
    "\u2013": "-",
    "\u2014": "-",
    "\u2012": "-",
    "\u2015": "-",
    "\u2212": "-",
    "\u00a0": " ",
    "\u200b": "",
    "\u00ad": "",
    "\u2026": "...",
}

_LINEBREAK_HYPHEN = re.compile(r"(?<=[A-Za-z])-[ \t]*\n[ \t]*")
_MULTISPACE = re.compile(r"[ \t]+")
_TOKEN = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")


def dehyphenate(text: str) -> str:
    """Re-join a word broken across lines: 'code-\\nswitching' -> 'code-switching'.

    Only an ASCII hyphen immediately followed by a line break is removed. An em
    or en dash at the end of a line is punctuation, not syllabification, so it
    survives and later folds to a spaced hyphen.
    """
    return _LINEBREAK_HYPHEN.sub("-", text.replace("\r\n", "\n").replace("\r", "\n"))


def normalize(text: str) -> str:
    """Unicode-normalise, fold typographic variants, collapse whitespace."""
    text = unicodedata.normalize("NFKC", dehyphenate(text))
    for src, dst in _FOLD.items():
        text = text.replace(src, dst)
    text = _MULTISPACE.sub(" ", text)
    # Collapse the padding that `pdftotext -layout` inserts between columns.
    text = re.sub(r"\n[ ]*\n+", "\n\n", text)
    return text


def flow(text: str) -> str:
    """Normalise and treat every line break as a single space.

    Use this when looking for a sentence that may be wrapped across several
    lines in a PDF: a hard line break is a rendering artefact, not a word gap.
    """
    return re.sub(r"\s+", " ", dehyphenate(normalize(text))).strip()


def tokens(text: str) -> list[str]:
    """Word tokens, lower-cased, hyphenation at line breaks already repaired."""
    return _TOKEN.findall(normalize(text).lower())


def token_multiset(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for tok in tokens(text):
        counts[tok] = counts.get(tok, 0) + 1
    return counts


_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\u2018\u201c(])")


def sentences(text: str) -> list[str]:
    """Split a block of text into sentence-sized units.

    Lines are kept as hard boundaries first (poster columns are not prose
    paragraphs), then each line is split on sentence-final punctuation.
    """
    out: list[str] = []
    for line in normalize(text).split("\n"):
        line = line.strip()
        if not line:
            continue
        for part in _SENT_SPLIT.split(line):
            part = part.strip()
            if part:
                out.append(part)
    return out


@dataclass(frozen=True)
class Span:
    """Location of a piece of text inside a source document."""

    file: str
    start: int  # offset in the normalised source text
    end: int
    line: int  # 1-based line number in the normalised source text

    def as_dict(self) -> dict:
        return {"file": self.file, "start": self.start, "end": self.end, "line": self.line}

    def __str__(self) -> str:
        return f"{self.file}:{self.line}"


def locate(needle: str, haystack_normalized: str) -> tuple[int, int] | None:
    """Find `needle` (already normalised) in `haystack` (already normalised)."""
    idx = haystack_normalized.find(needle)
    if idx < 0:
        return None
    return idx, idx + len(needle)


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def ordered_contains(haystack: str, needle: str, max_gap: int = 20) -> bool:
    """Are the words of `needle` present in `haystack`, in order, close together?

    Needed because multi-column PDFs interleave reading order: a sentence can be
    interrupted by a line from the neighbouring column. Requiring an exact
    substring would report a sentence that is plainly on the poster as missing.
    Requiring the exact word sequence, in order, with at most `max_gap` foreign
    words between neighbours, still rejects a paraphrase.
    """
    hay = tokens(haystack)
    want = tokens(needle)
    if not want:
        return True
    if len(want) > len(hay):
        return False
    # Words are matched as whole tokens with a bounded number of foreign tokens
    # allowed between neighbours; a plain greedy scan would abort on the first
    # occurrence of the opening word, which is common in repeated poster labels.
    sep = rf"(?:\s+\S+){{0,{max_gap}}}\s+"
    pattern = r"(?<!\S)" + sep.join(re.escape(w) for w in want) + r"(?!\S)"
    return re.search(pattern, " ".join(hay)) is not None


def sha256_text(text: str) -> str:
    import hashlib

    return hashlib.sha256(text.encode("utf-8")).hexdigest()