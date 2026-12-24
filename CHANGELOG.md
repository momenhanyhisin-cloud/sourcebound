# Changelog

## 0.2.2 — 2026-12-24

- **The artefact the poster promised is now published.** `notebooks/ailem2027/` holds three runnable Wolfram Notebooks (text feature extraction, LLM-vs-human annotation, audit trail), the 168-token GDPR Art. 5 excerpt and closed-class list they run on, a 90-minute lesson plan, a verification record and a deterministic generator. Until this release the poster's "full notebook shared as downloadable template" label described something a reader could not obtain.
- Verified by execution, not by inspection. Each `.nb` was fetched back from this repository's raw URLs, fingerprinted with `Hash[..., "SHA256"]`, parsed with `ToExpression`, and every input cell evaluated with `Check[ToExpression[code], $Failed]` in Wolfram Language 15.0.1 (Linux-x86-64) on 24 December 2026. 18/19/15 cells, 3/3/4 input cells, no failures. Remote and local SHA-256 matched for all nine published files. `notebooks/ailem2027/VERIFICATION.md` records the returned values.
- **A corpus that could not be checked was replaced by one that can.** Earlier posters quoted "166 words, LD 0.53, 88 lexical candidates, 2.41 / 1.81 per 100". That corpus was never published, so the figures were not reproducible. The published excerpt yields 168 tokens, 149 alphabetic, 77 lexical candidates, density proxy 0.458, deontic 2.381 and qualifiers 1.786 per 100 words. The marker counts (shall 2, must 1, may 1; where necessary 1, insofar as 1, subject to 1) are unchanged. Removing the modals from the closed-class list moves the proxy 0.458 → 0.482, which is the teaching point of Module 1 Step 3.
- Two honesty labels are load-bearing and are stated in the notebooks themselves: Module 2's comparison summary is **author-written, not a recorded model output** (marked in three places, and the notebook makes no model call), and the density figure is a **closed-class proxy, not a validated POS count**.
- Added `rules/ailem2027_v3.json`: v2 plus A6, A7 and A8.
  - **A6 (R14)** corrects the word-count scope — the reference block and the author line are not body prose, and the author-email pattern had stopped matching after the address was corrected. `body_words_max` stays at 650. Both scopes are reported (v5: 712 old / 633 new; v6: 644 new) so the scope change cannot be read as editing. The candidate reached 644 by cutting prose across three passes.
  - **A7 (R15)** sets `qr_slots` 4 → 0. This is not a relaxation: the four slots were placeholders because the links did not exist, and all four are now real. R15's live-URL-in-a-declared-slot check is untouched.
  - **A8 (R02/R06)** is a tightening. `required_strings` gains the published notebook path, so deleting the address a reader needs now fails the build; `code_markers` gains `StringCases[`, the function the published code actually uses.
- A draft amendment was **withdrawn** and the pack says so. It would have relabelled the snippet "shared on request" while no public copy existed. An honest label was the wrong fix for a missing artefact; publishing the artefact made the original label true again.
- Added the v6 fixture set: `v6_reading.txt`, `layout_16x9_v6.json` (measured from the delivered v6 PDF), `placeholders_v6.json` (**empty** — no open gaps) and `v6_negative_control.txt`.
- The v3 pack reports v6 as **PASS, 0 errors, 10 warnings**, and `release` exits **0**. The tenth warning is a fifth undeclared grey, `#263244` at 2.7% of text, surfaced by measuring v6's own colours. It is reported, not tuned out. The four font-floor warnings and their unchanged floors (38/17/11/8.5 pt against 33.0/14.6/9.9/7.1 pt) carry forward from A5.
- Integrity check for the new amendments: the committed negative control returns **10 errors** (R01 ×3, R02 ×2, R02b, R03 ×3, R04). The added required strings fire when the address is removed.
- Added `tests/test_ailem_v3.py` — 25 tests covering the amendment log, the empty registry, the word count, the release gate, five single-mutation controls, the whole-artwork control, and structural checks on the published notebooks (notebook header, input-cell counts, **no cached outputs**, corpus length, deterministic generator). The Wolfram execution itself needs a kernel and is recorded in `VERIFICATION.md` rather than re-run in CI.
- CI gains a v6 fidelity job: lint must pass, `release` must exit 0, and the negative control must still fail. `SHA256SUMS` extended to the published notebooks, the v3 pack and the v6 fixtures.
- **Citation metadata corrected.** `CITATION.cff` previously carried `version: 0.2.1` alongside the DOI of the v0.2.0 archive, which asserted a match that does not exist. The version DOIs are now `identifiers` with an explicit note that the archive holds v0.2.0. The poster carries the repository URL and version instead of a DOI, for the same reason.
- Version bumped to 0.2.2. No tag or release was created from this environment; the Zenodo DOI still resolves to 0.2.0 until a new version is deposited.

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
