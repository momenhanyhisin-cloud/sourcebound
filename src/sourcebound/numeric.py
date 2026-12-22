"""Numeric provenance gate (P-N1–P-N6).

This module implements the six-field checklist described in
``docs/reproducibility-and-discretization.md``.  It does not judge whether a
number is *correct*; it checks whether the record that claims the number is
complete enough to be re-checked.

Record format (JSON)::

    {
      "claims": [
        {
          "id": "N1",
          "quote": "the model uses about 84 GB",
          "value": "84 GB",
          "domain_unit": "...",        # P-N1
          "discretization": "...",     # P-N2
          "solver_tolerance": "...",   # P-N3
          "mode_version": "...",       # P-N4
          "uncertainty": "...",        # P-N5
          "premises": "..."            # P-N6
        }
      ],
      "allow_unclaimed": ["7B"]
    }

``allow_unclaimed`` is optional: numbers that are identifiers or incidental
labels rather than claims.  In ``--strict`` mode every number found in the
text must be covered by a quote or by this list.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

FIELDS = (
    ("P-N1", "domain_unit"),
    ("P-N2", "discretization"),
    ("P-N3", "solver_tolerance"),
    ("P-N4", "mode_version"),
    ("P-N5", "uncertainty"),
    ("P-N6", "premises"),
)

# Numbers with optional decimals/commas and optional percent.  This is a scan
# aid, not a semantic parser: "7B" yields "7", "12N" yields "12".
_NUMBER = re.compile(r"(?<![\w.])\d+(?:[,\u066c]\d{3})*(?:\.\d+)?(?:\s?%)?")


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _blank(value) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict, set)):
        return len(value) == 0
    return False


def _as_text(value) -> str:
    if isinstance(value, (list, tuple)):
        return "; ".join(str(v) for v in value)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    return str(value)


def validate(records: dict) -> dict:
    """Validate the schema of a records object; return normalised claims."""
    if not isinstance(records, dict):
        raise ValueError("records root must be a JSON object")
    claims = records.get("claims")
    if not isinstance(claims, list) or not claims:
        raise ValueError("records must contain a non-empty 'claims' list")
    seen = set()
    out = []
    for idx, claim in enumerate(claims):
        if not isinstance(claim, dict):
            raise ValueError(f"claim #{idx} must be an object")
        cid = claim.get("id")
        if not isinstance(cid, str) or not cid.strip():
            raise ValueError(f"claim #{idx} has no string id")
        if cid in seen:
            raise ValueError(f"duplicate claim id: {cid}")
        seen.add(cid)
        out.append(claim)
    allowed = records.get("allow_unclaimed", [])
    if not isinstance(allowed, list) or any(not isinstance(x, str) for x in allowed):
        raise ValueError("allow_unclaimed must be a list of strings")
    return {"claims": out, "allow_unclaimed": allowed}


def audit(text: str, records: dict, strict: bool = False) -> dict:
    """Check every numeric claim record against ``text``.

    Returns a JSON-serialisable report.  ``ok`` means every claim has all six
    fields and a quote that occurs in the text (and, in strict mode, every
    number in the text is claimed or explicitly allowed).
    """
    data = validate(records)
    norm_text = _norm(text)
    norm_quotes = []
    issues = []
    items = []

    for claim in data["claims"]:
        cid = claim["id"]
        missing_fields = [code for code, key in FIELDS if _blank(claim.get(key))]
        quote = claim.get("quote", "")
        quote_missing = False
        if _blank(quote) or not isinstance(quote, str):
            quote_missing = True
            missing_fields.append("quote")
        else:
            nq = _norm(quote)
            if nq not in norm_text:
                quote_missing = True
            norm_quotes.append(nq)

        status = "ok" if not missing_fields and not quote_missing else "incomplete"
        item = {
            "id": cid,
            "status": status,
            "value": claim.get("value", ""),
            "missing_fields": missing_fields,
            "quote": quote if isinstance(quote, str) else "",
            "quote_found": not quote_missing,
        }
        items.append(item)
        if missing_fields:
            issues.append({"id": cid, "kind": "missing_fields", "fields": missing_fields})
        if quote_missing and "quote" not in missing_fields:
            issues.append({"id": cid, "kind": "quote_not_found", "quote": quote})

    numbers = _NUMBER.findall(norm_text)
    unclaimed = []
    if strict:
        allowed_numbers = set()
        for token in data["allow_unclaimed"]:
            allowed_numbers.update(_NUMBER.findall(token))
        for num in numbers:
            if num in allowed_numbers or any(num in q for q in norm_quotes):
                continue
            unclaimed.append(num)
        if unclaimed:
            issues.append({"id": None, "kind": "unclaimed_numbers", "numbers": unclaimed})

    return {
        "ok": not issues,
        "strict": bool(strict),
        "claim_count": len(items),
        "numbers_in_text": len(numbers),
        "items": items,
        "issues": issues,
        "unclaimed_numbers": unclaimed,
    }


def render(report: dict) -> str:
    lines = [
        "numeric provenance audit",
        f"claims: {report['claim_count']} | numbers in text: {report['numbers_in_text']} | strict: {report['strict']}",
    ]
    for item in report["items"]:
        mark = "OK" if item["status"] == "ok" else "INCOMPLETE"
        lines.append(f"  [{mark}] {item['id']}: {item['value'] or '(no value)'}")
        if item["missing_fields"]:
            lines.append(f"      missing: {', '.join(item['missing_fields'])}")
        if item["quote"] and not item["quote_found"]:
            lines.append(f"      quote not found: {item['quote']!r}")
    if report["unclaimed_numbers"]:
        lines.append("  unclaimed numbers: " + ", ".join(report["unclaimed_numbers"]))
    lines.append("NUMERIC PROVENANCE OK" if report["ok"] else "NUMERIC PROVENANCE INCOMPLETE")
    return "\n".join(lines)


def audit_files(text_path: str, records_path: str, strict: bool = False) -> dict:
    text = Path(text_path).read_text(encoding="utf-8")
    with open(records_path, encoding="utf-8") as fh:
        records = json.load(fh)
    return audit(text, records, strict=strict)
