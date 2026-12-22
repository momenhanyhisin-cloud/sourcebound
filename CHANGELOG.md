# Changelog

## Unreleased — 2026-12-22

- Added `sourcebound numeric --text FILE --records JSON [--strict] [--json OUT]`: implements P-N1–P-N6 for numeric claims (six required provenance fields, quote occurrence, optional strict number coverage with `allow_unclaimed`). Added `src/sourcebound/numeric.py`, `fixtures/numeric/`, and 6 tests (`tests/test_numeric.py`); test count: 101 → 107.
- Added `sourcebound ledger check --ledger ledger.json [--root DIR] [--json OUT]`: re-reads every recorded span through the same text/PDF extractor used by `init`, reports `text_mismatch`, `out_of_range`, `missing_file`, `unreadable_file`, `line_mismatch`, or `missing_span`, and exits 0 (all resolve) / 1 (drift found) / 2 (bad input). Read-only; does not rewrite the ledger.
- Added 7 regression tests (`tests/test_ledger_check.py`): clean resolution, edited source text, deleted source, relative-path `--root`, CLI exit codes, every drift kind (missing/unreadable/bad/out-of-range/mismatch), and JSON output/bad input.
- `ledger check` now reports a non-integer `line` or non-object `source_span` as `bad_span` instead of raising; added a PDF-backed span re-check test in `tests/test_pdf_init.py`. Test count: 93 → 101.

## 0.2.0 — 2026-12-05

- `init --baseline` now accepts a PDF: the baseline is read through the column-aware reading-order extractor, so the approved artwork itself can be the ledger's baseline. Spans of PDF-backed claims are offsets into the extracted, normalised text (`tests/test_pdf_init.py`, skipped without pymupdf).
- Fixed a real defect exposed by the new tests: in a single-column PDF all text blocks share the same centre x, and the column-clustering sort compared block dicts and raised `TypeError`. Sorting now keys on the centre only; ties keep page order (stable sort).
- A corrupt or unreadable PDF now produces exit code 2 with a clear message instead of an unhandled pymupdf exception.
- Added `rules/starter.json`, a minimal project-neutral pack, and `fixtures/starter/`, a clearly-labelled **synthetic** worked example, with 8 tests proving the tool is not hard-wired to the AILEM poster.
- `--version` reads the package version instead of a hardcoded string.
- Verified `pip install .` in a clean virtualenv: the `sourcebound` console script and `python -m sourcebound` both work.
- Test count: 68 → 80, green on Python 3.10 and 3.12.

## 0.1.0 — 2026-12-05

- Initial release: claim ledger, drift linter (R01–R19 rule identifiers, 21 executable + 2 manual), placeholder contract with release gate, dual-layout token consistency, PDF measurement, provenance receipt, CLI with documented exit codes 0/1/2.
- AILEM 2027 rule pack transcribed from the author's handover memo; real fixtures (both poster layouts, memo, measured layout specs, placeholder registry).
- 68 tests; CI runs the test matrix (3.10/3.12) plus a fidelity job that requires the approved artwork to lint clean and the release to stay blocked while gaps are open.
