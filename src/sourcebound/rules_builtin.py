"""Executable implementations of the fidelity rules.

Every rule is a pure function ``fn(ctx) -> list[Finding]``. Rules are wired to
identifiers (R01 ... R19) through ``REGISTRY``. A rule identifier that appears
in a rule pack but has no implementation is a configuration error, not a silent
skip -- see ``linter.load_pack``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import ledger as ledger_mod
from . import textutil

ERROR = "error"
WARN = "warn"
INFO = "info"


@dataclass
class Finding:
    rule: str
    group: str
    severity: str
    message: str
    location: str = ""
    excerpt: str = ""
    suggestion: str = ""

    def as_dict(self) -> dict:
        return {
            "rule": self.rule,
            "group": self.group,
            "severity": self.severity,
            "message": self.message,
            "location": self.location,
            "excerpt": self.excerpt,
            "suggestion": self.suggestion,
        }


@dataclass
class Context:
    """Everything a rule may look at."""

    text: str
    path: str = "stdin"
    ledger: dict | None = None
    config: dict = field(default_factory=dict)
    layout: dict | None = None
    placeholders: list[dict] = field(default_factory=list)
    intent_text: str = ""

    @property
    def content(self) -> dict:
        return self.config.get("content", {})

    @property
    def layout_cfg(self) -> dict:
        return self.config.get("layout", {})


def _lines(text: str):
    for i, line in enumerate(text.split("\n"), start=1):
        yield i, line


def _find_all(pattern: str, text: str, flags=re.IGNORECASE):
    for m in re.finditer(pattern, text, flags):
        line = text.count("\n", 0, m.start()) + 1
        yield line, m.group(0), m.start()


# ---------------------------------------------------------------- content rules


def r01_unbound(ctx: Context) -> list[Finding]:
    """Every sentence must map to a ledger claim or a declared structural label."""
    out: list[Finding] = []
    if not ctx.ledger:
        return [
            Finding("R01", "content", ERROR, "no ledger supplied; unbound-sentence check cannot run")
        ]
    structural = [re.compile(p, re.IGNORECASE) for p in ctx.content.get("structural_patterns", [])]
    min_chars = int(ctx.content.get("min_sentence_chars", 12))
    claims = [c["text"] for c in ctx.ledger.get("claims", [])]
    gap = int(ctx.content.get("claim_match_gap", 8))
    for sent in textutil.sentences(ctx.text):
        if len(sent) < min_chars:
            continue
        if any(p.search(sent) for p in structural):
            continue
        if any(
            textutil.ordered_contains(sent, claim, gap)
            or textutil.ordered_contains(claim, sent, gap)
            for claim in claims
        ):
            continue
        out.append(
            Finding(
                "R01",
                "content",
                ERROR,
                "sentence has no claim mapping in the ledger (unbound)",
                ctx.path,
                sent,
                "add a ledger claim with a locatable source span, or delete the sentence",
            )
        )
    return out


def r01w_baseline_only(ctx: Context) -> list[Finding]:
    """Claims that only the baseline saw cannot be traced to the constraint source."""
    if not ctx.ledger:
        return []
    lonely = [
        c
        for c in ctx.ledger.get("claims", [])
        if c["status"] == "verified" and not c.get("also_in")
    ]
    if not lonely:
        return []
    sample = ", ".join(c["id"] for c in lonely[:5])
    return [
        Finding(
            "R01w",
            "content",
            WARN,
            f"{len(lonely)} of {len(ctx.ledger.get('claims', []))} verified claim(s) were located "
            f"in the baseline only, not in the constraint source (e.g. {sample})",
            ctx.ledger.get("baseline", ""),
            "",
            "confirm each against the primary source before submission; the full list is in the receipt",
        )
    ]


def r02_preliminary(ctx: Context) -> list[Finding]:
    token = ctx.content.get("preliminary_token", "preliminary")
    if re.search(rf"\b{re.escape(token)}", ctx.text, re.IGNORECASE):
        return []
    return [
        Finding(
            "R02",
            "content",
            ERROR,
            f"pilot wording present without the required qualifier '{token}'",
            ctx.path,
            "",
            "write 'preliminary qualitative observations' instead of a result claim",
        )
    ]


def r02b_required_boundary(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    hay = textutil.flow(ctx.text)
    gap = int(ctx.content.get("required_string_gap", 20))
    for item in ctx.content.get("required_strings", []):
        if not textutil.ordered_contains(hay, item["text"], gap):
            out.append(
                Finding(
                    item["id"],
                    "content",
                    ERROR,
                    f"required sentence missing: {item['text']}",
                    ctx.path,
                    "",
                    "insert the sentence verbatim; do not paraphrase it",
                )
            )
    return out


def r03_banned_quantifiers(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    for item in ctx.content.get("banned_patterns", []):
        for line, hit, _ in _find_all(item["pattern"], ctx.text):
            out.append(
                Finding(
                    item.get("id", "R03"),
                    "content",
                    ERROR,
                    item.get("message", "banned wording"),
                    f"{ctx.path}:{line}",
                    hit,
                    item.get("suggestion", "use neutral wording"),
                )
            )
    return out


def r04_brands(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    for brand in ctx.content.get("brands", []):
        for line, hit, _ in _find_all(rf"\b{re.escape(brand)}\b", ctx.text):
            out.append(
                Finding(
                    "R04",
                    "content",
                    ERROR,
                    f"product brand name '{brand}' in the deliverable",
                    f"{ctx.path}:{line}",
                    hit,
                    "replace with 'commercial LLMs' / 'chatbots'",
                )
            )
    return out


_CITATION = re.compile(
    r"\([A-Z][A-Za-z\-]+(?:\s(?:&|and)\s[A-Z][A-Za-z\-]+)?,?\s(?:19|20)\d{2}[a-z]?\)"
    r"|\b[A-Z][A-Za-z\-]+\s+et\s+al\.?,?\s(?:19|20)\d{2}"
)


def r05_new_citations(ctx: Context) -> list[Finding]:
    allowed_years = set(ctx.content.get("allowed_years", []))
    out: list[Finding] = []
    for line, hit, _ in _find_all(_CITATION.pattern, ctx.text):
        year = re.search(r"(?:19|20)\d{2}", hit)
        if year and year.group(0) in allowed_years:
            continue
        out.append(
            Finding(
                "R05",
                "content",
                ERROR,
                "citation-shaped string not present in the source materials",
                f"{ctx.path}:{line}",
                hit,
                "remove it or write 'to be confirmed'",
            )
        )
    return out


def r05b_anchor_whitelist(ctx: Context) -> list[Finding]:
    allowed = [textutil.normalize(a).lower() for a in ctx.content.get("allowed_anchors", [])]
    hay = textutil.normalize(ctx.text)
    out: list[Finding] = []
    for m in re.finditer(r"([A-Z][A-Za-z\-]+-school\s+[a-z]+|online course on [A-Z][^.;\n]{3,60})", hay):
        span = m.group(1).lower()
        if not any(a in span or span in a for a in allowed):
            out.append(
                Finding(
                    "R05b",
                    "content",
                    ERROR,
                    "theoretical anchor outside the whitelist",
                    ctx.path,
                    m.group(1),
                    "only the two declared anchors are allowed; remove or get approval",
                )
            )
    return out


def r05c_reference_pointer(ctx: Context) -> list[Finding]:
    needle = ctx.content.get("reference_pointer")
    if not needle:
        return []
    if textutil.ordered_contains(ctx.text, needle, int(ctx.content.get("required_string_gap", 20))):
        return []
    return [
        Finding(
            "R05c",
            "content",
            ERROR,
            f"missing pointer sentence: {needle}",
            ctx.path,
            "",
            "insert verbatim",
        )
    ]


def r06_snippet_label(ctx: Context) -> list[Finding]:
    label = ctx.content.get("snippet_label")
    code_markers = ctx.content.get("code_markers", [])
    if not label or not code_markers:
        return []
    has_code = any(marker in ctx.text for marker in code_markers)
    if not has_code:
        return []
    if textutil.ordered_contains(ctx.text, label, int(ctx.content.get("snippet_label_gap", 24))):
        return []
    return [
        Finding(
            "R06",
            "content",
            ERROR,
            "code block shown without the illustrative-snippet label",
            ctx.path,
            "",
            f"add: {label}",
        )
    ]


def r07_term_drift(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    for canonical, variants in ctx.content.get("term_variants", {}).items():
        for variant in variants:
            for line, hit, _ in _find_all(rf"\b{re.escape(variant)}\b", ctx.text):
                out.append(
                    Finding(
                        "R07",
                        "content",
                        ERROR,
                        f"term drift: '{hit}' should read '{canonical}'",
                        f"{ctx.path}:{line}",
                        hit,
                        f"replace with '{canonical}'",
                    )
                )
    return out


def r08_self_praise(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    for phrase in ctx.content.get("banned_self_praise", []):
        for line, hit, _ in _find_all(rf"\b{re.escape(phrase)}", ctx.text):
            out.append(
                Finding(
                    "R08",
                    "content",
                    ERROR,
                    "self-praise wording",
                    f"{ctx.path}:{line}",
                    hit,
                    "delete; describe what the artefact does, not how good it is",
                )
            )
    return out


def r15_qr_links(ctx: Context) -> list[Finding]:
    out: list[Finding] = []
    for line, hit, _ in _find_all(r"https?://\S+", ctx.text):
        out.append(
            Finding(
                "R15",
                "content",
                ERROR,
                "a live URL appears in a QR slot that is declared a placeholder",
                f"{ctx.path}:{line}",
                hit,
                "keep the slot as an explicit placeholder until the owner supplies the link",
            )
        )
    qr = int(ctx.content.get("qr_slots", 0))
    if qr:
        declared = len(re.findall(r"placeholder", ctx.text, re.IGNORECASE))
        if declared < qr:
            out.append(
                Finding(
                    "R15",
                    "content",
                    ERROR,
                    f"{qr} QR slots declared but only {declared} are labelled placeholder",
                    ctx.path,
                    "",
                    "label every QR slot 'QR placeholder'",
                )
            )
    return out


def r18_evasion_intent(ctx: Context) -> list[Finding]:
    if not ctx.intent_text:
        return []
    patterns = ctx.content.get(
        "evasion_patterns", ["降重", "降AIGC", "规避查重", "绕过检测", "bypass plagiarism"]
    )
    out: list[Finding] = []
    for pat in patterns:
        if pat.lower() in ctx.intent_text.lower():
            out.append(
                Finding(
                    "R18",
                    "process",
                    ERROR,
                    f"request asks for '{pat}', which this tool will not support",
                    "intent",
                    pat,
                    "rewrite the content yourself; no rewrite-to-evade path exists here",
                )
            )
    return out


# ----------------------------------------------------------------- layout rules


def _munsell_contrast(fg: str, bg: str) -> float:
    def channel(hex_colour: str) -> tuple[float, float, float]:
        h = hex_colour.lstrip("#")
        if len(h) != 6:
            raise ValueError(f"colour must be #RRGGBB: {hex_colour}")
        return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]

    def luminance(hex_colour: str) -> float:
        def lin(c: float) -> float:
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

        r, g, b = (lin(c) for c in channel(hex_colour))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def r09_page(ctx: Context) -> list[Finding]:
    spec = (ctx.layout or {}).get("page")
    if not spec:
        return [Finding("R09", "layout", ERROR, "layout spec has no page block")]
    out: list[Finding] = []
    if int(spec.get("pages", 0)) != 1:
        out.append(Finding("R09", "layout", ERROR, "artwork must be a single page"))
    for key in ("width_mm", "height_mm"):
        if not isinstance(spec.get(key), (int, float)) or spec[key] <= 0:
            out.append(Finding("R09", "layout", ERROR, f"page.{key} missing or non-numeric"))
    formats = ctx.layout_cfg.get("formats", {})
    expected = formats.get(spec.get("format"), ctx.layout_cfg.get("expected_page_mm", {}))
    for key, want in expected.items():
        got = spec.get(key)
        tol = float(ctx.layout_cfg.get("page_tolerance_mm", 0.5))
        if not isinstance(got, (int, float)) or abs(got - want) > tol:
            out.append(
                Finding(
                    "R09",
                    "layout",
                    ERROR,
                    f"page.{key}={got} differs from the declared format ({want}mm)",
                    ctx.path,
                )
            )
    return out


def r10_fonts(ctx: Context) -> list[Finding]:
    minima = ctx.layout_cfg.get("font_minima_pt_by_format", {}).get(
        (ctx.layout or {}).get("format"), ctx.layout_cfg.get("font_minima_pt", {})
    )
    fonts = {f["role"]: f["pt"] for f in (ctx.layout or {}).get("fonts", [])}
    tol = float(ctx.layout_cfg.get("font_tolerance_pt", 0.5))
    out: list[Finding] = []
    for role, minimum in minima.items():
        value = fonts.get(role)
        if value is None:
            out.append(Finding("R10", "layout", ERROR, f"no font size declared for role '{role}'"))
        elif value + tol < minimum:
            out.append(
                Finding(
                    "R10",
                    "layout",
                    ERROR,
                    f"role '{role}' is {value}pt, below the {minimum}pt floor",
                    ctx.path,
                    suggestion=f"raise to >= {minimum}pt",
                )
            )
    return out


def r11_contrast(ctx: Context) -> list[Finding]:
    colours = (ctx.layout or {}).get("colours", {})
    body = colours.get("text")
    bg = colours.get("background")
    out: list[Finding] = []
    if body and bg:
        ratio = _munsell_contrast(body, bg)
        minimum = float(ctx.layout_cfg.get("min_body_contrast", 7.0))
        if ratio + 1e-9 < minimum:
            out.append(
                Finding(
                    "R11",
                    "layout",
                    ERROR,
                    f"body text contrast {ratio:.2f}:1 is below {minimum}:1",
                    ctx.path,
                    suggestion="darken the text colour on a white background",
                )
            )
    lh = (ctx.layout or {}).get("line_height")
    if isinstance(lh, (int, float)):
        lo, hi = ctx.layout_cfg.get("line_height_range", [1.2, 1.3])
        if not (lo - 1e-9 <= lh <= hi + 1e-9):
            out.append(
                Finding("R11", "layout", ERROR, f"line height {lh} outside {lo}-{hi}", ctx.path)
            )
    return out


def r12_palette(ctx: Context) -> list[Finding]:
    """Every colour carrying real text must belong to the declared palette.

    Two inputs are supported: hand-declared roles (``colours``) and measured
    usage (``colours_by_usage``, produced by ``sourcebound measure``). The second
    is what catches a fourth grey that nobody wrote down.
    """
    allowed = {c.upper() for c in ctx.layout_cfg.get("palette", [])}
    out: list[Finding] = []
    declared = (ctx.layout or {}).get("colours", {})
    for role, value in declared.items():
        if value.upper() not in allowed:
            out.append(
                Finding(
                    "R12",
                    "layout",
                    ERROR,
                    f"colour '{role}' = {value} is outside the three-colour system",
                    ctx.path,
                    suggestion="use only the declared palette",
                )
            )
    threshold = float(ctx.layout_cfg.get("palette_share_threshold", 0.02))
    seen: set[str] = set()
    for entry in (ctx.layout or {}).get("colours_by_usage", []):
        colour = entry.get("colour", "").upper()
        if entry.get("share", 0) < threshold or colour in allowed or colour in seen:
            continue
        seen.add(colour)
        out.append(
            Finding(
                "R12",
                "layout",
                ERROR,
                f"measured colour {colour} carries {entry.get('share', 0):.1%} of the text but is "
                "outside the declared palette",
                ctx.path,
                suggestion="replace it with a palette colour, or amend the rule pack on purpose",
            )
        )
    return out


def r13_decor(ctx: Context) -> list[Finding]:
    decor = (ctx.layout or {}).get("decor", {})
    limits = ctx.layout_cfg.get("decor_limits", {})
    out: list[Finding] = []
    for key, limit in limits.items():
        got = decor.get(key, 0)
        if isinstance(got, bool):
            if got and not limit:
                out.append(Finding("R13", "layout", ERROR, f"decorative feature '{key}' is banned"))
        elif isinstance(got, (int, float)) and got > limit:
            out.append(
                Finding("R13", "layout", ERROR, f"'{key}' = {got} exceeds the limit of {limit}")
            )
    return out


def body_word_count(text: str, exclude_patterns: list[str]) -> int:
    patterns = [re.compile(p, re.IGNORECASE) for p in exclude_patterns]
    total = 0
    for _, line in _lines(text):
        stripped = line.strip()
        if not stripped:
            continue
        if any(p.search(stripped) for p in patterns):
            continue
        total += len(textutil.tokens(stripped))
    return total


def r14_counts(ctx: Context) -> list[Finding]:
    limits = ctx.layout_cfg.get("count_limits", {})
    spec = ctx.layout or {}
    out: list[Finding] = []
    images = len(spec.get("figures", []))
    if "images_max" in limits and images > limits["images_max"]:
        out.append(
            Finding("R14", "layout", ERROR, f"{images} figures exceed the limit of {limits['images_max']}")
        )
    words = body_word_count(ctx.text, ctx.layout_cfg.get("body_exclude_patterns", []))
    max_words = limits.get("body_words_max")
    if max_words and words > max_words:
        out.append(
            Finding("R14", "layout", ERROR, f"body carries {words} words, limit {max_words}")
        )
    for section in spec.get("sections", []):
        cap = limits.get("section_words_max")
        if cap and section.get("words", 0) > cap:
            out.append(
                Finding(
                    "R14",
                    "layout",
                    ERROR,
                    f"section '{section.get('name')}' has {section.get('words')} words, limit {cap}",
                )
            )
    whitespace = spec.get("whitespace_ratio")
    floor = limits.get("whitespace_min")
    if floor and isinstance(whitespace, (int, float)) and whitespace < floor:
        out.append(
            Finding("R14", "layout", ERROR, f"whitespace {whitespace:.2f} below {floor}")
        )
    return out


# ------------------------------------------------------------------ placeholders


def r19_placeholders(ctx: Context) -> list[Finding]:
    from .placeholder import scan

    out: list[Finding] = []
    found = scan(ctx.text)
    declared = {p["marker"]: p for p in ctx.placeholders}
    for hit in found:
        if hit.marker not in declared:
            out.append(
                Finding(
                    "R19",
                    "content",
                    ERROR,
                    f"undeclared placeholder '{hit.marker}' in the deliverable",
                    f"{ctx.path}:{hit.line}",
                    hit.context,
                    "declare it in placeholders.json with an owner and a blocking flag",
                )
            )
    return out


REGISTRY = {
    "R01": r01_unbound,
    "R01w": r01w_baseline_only,
    "R02": r02_preliminary,
    "R02b": r02b_required_boundary,
    "R03": r03_banned_quantifiers,
    "R04": r04_brands,
    "R05": r05_new_citations,
    "R05b": r05b_anchor_whitelist,
    "R05c": r05c_reference_pointer,
    "R06": r06_snippet_label,
    "R07": r07_term_drift,
    "R08": r08_self_praise,
    "R09": r09_page,
    "R10": r10_fonts,
    "R11": r11_contrast,
    "R12": r12_palette,
    "R13": r13_decor,
    "R14": r14_counts,
    "R15": r15_qr_links,
    "R18": r18_evasion_intent,
    "R19": r19_placeholders,
}

# Rules that are process conventions rather than text assertions. They are
# reported as "manual" so the report never pretends they were machine-checked.
MANUAL_RULES = {
    "R16": "deliver a 3-line outline first, then the full output without stopping for confirmation",
    "R17": "end with a self-check block of at most 8 lines",
}