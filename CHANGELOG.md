# Changelog

## 0.2.1 — 2026-12-23

- **A rule pack can now be amended without being rewritten.** Added `rules/ailem2027_v2.json`: v1 plus an `amendments` array of five entries (A1–A5). Each entry names the rule, the old and the new value, the reviewer comment that authorises the change, why it was needed, and what would have to become true for it to be tightened again. Every loosening is visible in a diff; nothing is edited in place.
- Added the v2 artwork as a fixture pair: `fixtures/ailem2027/v2_reading.txt` (reading-order text of the revised poster) and `fixtures/ailem2027/layout_16x9_v2.json` (font roles, colours and figure inventory measured from the delivered v2 PDF with `sourcebound measure`). Also `placeholders_v2.json`, which registers the fourth QR slot the revision introduced.
- The v2 pack reports the v2 artwork as **PASS, 0 errors, 9 warnings**. Four of the warnings are font-floor deviations the pack refuses to hide: A5 demotes R10 to a warning while leaving the floors at their v1 values (38/17/11/8.5 pt), so the 33.0/14.6/9.9/7.1 pt measurement travels into the receipt instead of being designed away.
- Integrity check for the amendments: re-running the v2 pack against a copy of the text with a banned quantifier, an unproven effect size, an unapproved citation and the evidence sentence deleted produces **6 errors** again (R01, R02, R02b, R03 x2, R05). The amendments moved wording and budgets; they did not switch checks off.
- Documented a real limitation found while writing A2: `R05` keys its citation allowlist by *year*, so approving a 2021 reference also approves any other 2021 reference. The pack records the three exact references with DOIs so the check can be finished by eye.
- Version bumped to 0.2.1. No tag or release was created from this environment; the Zenodo DOI still resolves to 0.2.0 until a new version is deposited.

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
