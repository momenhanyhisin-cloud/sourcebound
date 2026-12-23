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
