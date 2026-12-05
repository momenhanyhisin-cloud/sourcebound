# Example outputs

Regenerated from the fixtures with the commands in the top-level README. They are committed so a reader can see the output shape without installing anything.

| File | Produced by |
|---|---|
| `lint_a0.md`, `lint_a0.json` | `lint` on the A0 artwork (PASS, 2 warnings) |
| `lint_16x9.md`, `lint_16x9.json` | `lint` on the 16:9 artwork (PASS, 2 warnings) |
| `dual_layout.txt` | `verify --geometry` on the two delivered PDFs |

The provenance receipt (`receipt.html`) is not committed: it embeds the full 77-claim ledger and goes stale the moment the ledger changes. Generate it with:

```bash
PYTHONPATH=src python3 -m sourcebound receipt --ledger /tmp/ledger.json \
  --lint-report examples/lint_16x9.json --placeholders fixtures/ailem2027/placeholders.json \
  --text fixtures/ailem2027/16x9_reading.txt \
  --artifact fixtures/ailem2027/16x9_reading.txt --out /tmp/receipt.html
```