# Fixtures — AILEM 2027 poster

These are the author's own conference materials, included so every check in the repository can be reproduced. Nothing here is synthetic.

| File | What it is | Role |
|---|---|---|
| `a0_reading.txt` | Text of the A0 print poster, extracted column by column | Approved baseline: the ledger is built from it |
| `16x9_reading.txt` | Text of the 16:9 screen poster, same extraction | Candidate for the lint and dual-layout checks |
| `handover_memo.txt` | The author's handover memo: 19 prohibitions, frozen wording, gap list | Constraint source for the ledger, and the origin of the rule pack |
| `layout_a0.json`, `layout_16x9.json` | Page size, font histogram, colour usage and whitespace **measured** from the delivered PDFs; four font roles declared by hand | Input to the layout rules |
| `placeholders.json` | Six declared gaps: abstract PDF, three QR links, poster number, screenshots | Input to `release` |

The PDFs themselves are not in the repository: they are the author's submission files. The reading-order text was produced by `sourcebound`'s own extractor, because a raw `pdftotext -layout` dump interleaves the three columns and breaks every sentence — that failure is what `dual.extract_pdf_reading_order` exists to fix. `measure` and `verify` work on them locally, and `examples/dual_layout.txt` records the result of running `verify` on the real pair.

The ledger is **not committed**: it is derived from `a0_reading.txt`, and a committed copy would drift away from its own baseline. Build it before linting, and the tests build it themselves:

```bash
PYTHONPATH=src python3 -m sourcebound init \
  --baseline fixtures/ailem2027/a0_reading.txt \
  --source fixtures/ailem2027/handover_memo.txt --out /tmp/ledger.json
```

Regenerate it in full:

```bash
PYTHONPATH=src python3 -m sourcebound init \
  --baseline fixtures/ailem2027/a0_reading.txt \
  --source fixtures/ailem2027/handover_memo.txt \
  --out fixtures/ailem2027/ledger.json
```

### The revised poster (v2, 2026-12-23)

`v2_reading.txt` is the reading-order text of the revised poster, `layout_16x9_v2.json` is what `measure` reported for it, and `placeholders_v2.json` registers the fourth QR slot the revision added. v2 is **not** a typo fix of v1: it adds a school-concept box, a discipline table and three references at the committee's request, so it needs its own baseline and its own pack.

```bash
PYTHONPATH=src python3 -m sourcebound init \
  --baseline fixtures/ailem2027/v2_reading.txt \
  --source fixtures/ailem2027/handover_memo.txt --out /tmp/ledger_v2.json

PYTHONPATH=src python3 -m sourcebound lint \
  --text fixtures/ailem2027/v2_reading.txt --ledger /tmp/ledger_v2.json \
  --rules rules/ailem2027_v2.json \
  --layout fixtures/ailem2027/layout_16x9_v2.json \
  --placeholders fixtures/ailem2027/placeholders_v2.json
```

Expected: PASS with 9 warnings — 4 font-floor deviations (A5), 4 undeclared greys (R12), 1 traceability gap (R01w). The v1 files stay exactly as they were: the v1 pack must keep failing on v1's own terms, otherwise the two versions stop being comparable.

### The submission candidate (v6, 2026-12-24)

`v6_reading.txt`, `layout_16x9_v6.json` and `placeholders_v6.json` describe the artwork as first brought to PASS, and run against `rules/ailem2027_v3.json`. The copy actually being submitted is **v6.1**, described at the foot of this file: a geometry-only revision under the same pack.

```bash
PYTHONPATH=src python3 -m sourcebound init \
  --baseline fixtures/ailem2027/v6_reading.txt \
  --source fixtures/ailem2027/handover_memo.txt --out /tmp/ledger_v6.json

PYTHONPATH=src python3 -m sourcebound lint \
  --text fixtures/ailem2027/v6_reading.txt --ledger /tmp/ledger_v6.json \
  --rules rules/ailem2027_v3.json \
  --layout fixtures/ailem2027/layout_16x9_v6.json \
  --placeholders fixtures/ailem2027/placeholders_v6.json

PYTHONPATH=src python3 -m sourcebound release \
  --text fixtures/ailem2027/v6_reading.txt --ledger /tmp/ledger_v6.json \
  --rules rules/ailem2027_v3.json \
  --layout fixtures/ailem2027/layout_16x9_v6.json \
  --placeholders fixtures/ailem2027/placeholders_v6.json
```

Expected: **PASS, 0 errors, 10 warnings**, and `RELEASE OK` with exit code 0. The warnings are 4 font floors (A5), 5 undeclared greys (R12) and 1 traceability gap (R01w). The fifth grey, `#263244`, is new in v6: it comes from the audit-record block and was found by measuring v6's own PDF rather than reusing v2's palette report.

Three things changed in the artwork itself, and each is visible in the fixtures:

- **The placeholder registry is empty.** v2 declared four QR slots because none of the four links existed. Two are now real QR codes — to the repository and to [`notebooks/ailem2027/`](../../notebooks/ailem2027/README.md) — and the other two became a published URL and a contact address. Both codes were decoded back to their target URLs before delivery.
- **There is no poster-number blank.** The review form carries `Abstract ID 12`, which identifies the abstract, not the poster; the committee has issued no poster number. The blank was deleted rather than filled, and the header prints the abstract ID only.
- **The corpus figures were recomputed.** The excerpt, the closed-class list and the code are published in `notebooks/ailem2027/`, so the numbers on the poster are now reproducible: 168 tokens, 77 lexical candidates, density proxy 0.458, 2.381 deontic markers and 1.786 qualifiers per 100 words. Earlier versions quoted figures from a corpus that was never published; those figures could not be checked and were replaced.

`v6_negative_control.txt` is the same text deliberately broken: notebook address removed, both evidence sentences deleted, an effect size and a proof claim added, a brand name in the title, an extra citation in the Columbia line. It must keep returning **10 errors** (R01 ×3, R02 ×2, R02b, R03 ×3, R04). If it ever passes, an amendment has switched a check off.

The v1 and v2 files are untouched. Each version must keep being judged on its own terms.

## v6.1 — the submission candidate

`v6_1_reading.txt`, `layout_16x9_v6_1.json` and `placeholders_v6_1.json`. Same pack, `rules/ailem2027_v3.json`; no amendment was needed because no rule-relevant property moved.

```bash
PYTHONPATH=src python3 -m sourcebound init \
  --baseline fixtures/ailem2027/v6_1_reading.txt \
  --source fixtures/ailem2027/handover_memo.txt --out /tmp/ledger_v61.json

PYTHONPATH=src python3 -m sourcebound lint \
  --text fixtures/ailem2027/v6_1_reading.txt --ledger /tmp/ledger_v61.json \
  --rules rules/ailem2027_v3.json \
  --layout fixtures/ailem2027/layout_16x9_v6_1.json \
  --placeholders fixtures/ailem2027/placeholders_v6_1.json

PYTHONPATH=src python3 -m sourcebound release \
  --text fixtures/ailem2027/v6_1_reading.txt --ledger /tmp/ledger_v61.json \
  --rules rules/ailem2027_v3.json \
  --layout fixtures/ailem2027/layout_16x9_v6_1.json \
  --placeholders fixtures/ailem2027/placeholders_v6_1.json
```

Expected: **PASS, 0 errors, 10 warnings**, `RELEASE OK`, exit code 0 — the same result as v6, which is the point.

What changed is the geometry. v6's middle column carried two cards against three in the outer columns, so its last card ended 53.8 mm above the left column's and the page read as lopsided. Card bottoms measured from the two delivered PDFs:

| column | v6 bottom | v6.1 bottom |
|---|---|---|
| left | 255.5 mm | 255.5 mm |
| middle | 201.7 mm | 255.2 mm |
| right | 243.3 mm | 255.2 mm |

The slack went into the Fig. 2 bar chart (12 mm → 44 mm) and the Table 1 cell padding, with smaller openings in the right column's audit record, QR images, timeline and step spacing. Nothing was moved between columns: the reading order `In[1]` … `In[8]` is preserved, because a balanced page that scrambles the argument is not an improvement.

Three checks make "geometry only" verifiable rather than a claim:

- `font_sizes_pt` and `colours_by_usage` in the v6.1 layout are identical to v6's, entry for entry.
- The reading-order text differs in exactly one line, the HTML `<title>`. Nothing printed on the poster changed, and the body count is still 644.
- `whitespace_ratio` moves 0.768 → 0.740, still above the pack's 0.25 floor.

`column_balance` in the layout fixture records both versions' card bottoms so the comparison can be re-read without re-rendering either PDF. `tests/test_ailem_v3.py::GeometryOnlyRevisionTests` asserts all of the above on every commit.
