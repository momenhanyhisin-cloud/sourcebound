# Numeric provenance fixture

`report.txt` carries a numeric claim; `records.json` gives its six provenance
fields (P-N1–P-N6) and allows `7B` as a model label rather than a claim.

```bash
PYTHONPATH=src python3 -m sourcebound numeric \
  --text fixtures/numeric/report.txt \
  --records fixtures/numeric/records.json --strict
```

The command exits 0 only when every claim has all six fields, its quote occurs
in the text, and (in `--strict`) every number is claimed or allowed.
