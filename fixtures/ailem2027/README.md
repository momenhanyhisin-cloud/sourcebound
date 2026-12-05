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