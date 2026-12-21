# Self-check

Run on 2026-12-05 in the build environment, against the bundled fixtures. Everything below was executed; nothing is asserted from memory.

## 1. Does the real artwork pass?

| Check | Command | Result |
|---|---|---|
| A0 lint | `lint --text fixtures/ailem2027/a0_reading.txt --layout layout_a0.json` | **PASS**, 0 errors, 2 warnings |
| 16:9 lint | `lint --text fixtures/ailem2027/16x9_reading.txt --layout layout_16x9.json` | **PASS**, 0 errors, 2 warnings |
| Tests | `python3 -m unittest discover -s tests -t tests` | **101 passed** on Python 3.12 and 3.10 (the ledger is built in-process, never read from a committed copy; 5 PDF-baseline tests skip when pymupdf is absent) |
| Dual layout | `verify --left A0.pdf --right 16x9.pdf --geometry` | identical token multisets; 841.0×1188.9mm and 559.8×315.0mm, one page each |

The two warnings are kept on purpose:

- **R01w** — 66 of 77 claims are traceable only to the poster itself, not to the constraint source. That is honest: the abstract PDF, which is the final basis for every academic fact, has not arrived. The number will drop when it does.
- **R12** — measured colour `#4A4A4A` carries 29.4% (A0) / 29.2% (16:9) of the text and is outside the declared three-colour system. This is a genuine deviation in the delivered artwork. `severity_overrides` demotes it to a warning so the pack documents the deviation instead of blocking on a decision that belongs to the author.

## 2. Are injected violations caught? (true positives)

Each row is a test in `tests/`; the surviving text of the artwork is modified in one place and the rule that owns that prohibition must fire.

| Injection | Rule | Test |
|---|---|---|
| "significantly improves" | R03 | `test_injected_quantifier` |
| "ChatGPT" | R04 | `test_injected_brand` |
| "(Smith, 2019)" | R05 | `test_injected_citation` |
| "award-winning" / "first of its kind" | R08 | `test_injected_self_praise` |
| "Frankfurt-school critical theory" | R05b | `test_injected_new_anchor` |
| "register-marker" | R07 | `test_injected_term_drift` |
| a live URL in a QR slot | R15 | `test_injected_url_in_qr_slot` |
| deleted boundary sentence | R02b | `test_deleted_boundary_sentence` |
| new sentence with no claim | R01 | `test_unbound_sentence` |
| removed "preliminary" | R02 | `test_removed_preliminary_qualifier` |
| undeclared `[TODO]` | R19 | `test_undeclared_placeholder` |
| "降重 / 降AIGC" request | R18 | `test_evasion_request_is_refused` |
| body at 24pt on A0 | R10 | `test_body_below_floor_is_caught` |
| 594×841mm declared as A0 | R09 | `test_page_size_mismatch` |
| amber body text (3.2:1) | R11 | `test_low_contrast_body` |
| 6 figures | R14 | `test_too_many_figures` |
| 2 gradients | R13 | `test_decorative_gradient_limit` |

## 3. Are false positives avoided? (true negatives)

- Both real artifacts lint clean (`test_16x9_reading_order_passes`, `test_a0_reading_order_passes`).
- The em dash at a line end in "Not a controlled study — no inferential statistics reported" is punctuation, not syllabification, and is not eaten by the hyphen repair (`test_em_dash_at_line_end_is_punctuation_not_syllabification`).
- A sentence split by a figure caption is still found (`test_interleaved_column_noise_tolerated`).
- Reflowing text across lines is not a content difference (`test_reflow_across_lines_is_not_a_difference`).
- A colour used for 0.1% of pixels of tracing is not a palette violation (`test_tracing_colour_only_is_not_flagged`).
- A0 fonts measured at 99.8 / 47.9 / 27.9 / 21.9pt pass the 100 / 48 / 28 / 22pt floors only because of an explicit 0.6pt measurement tolerance; the tolerance is a pack parameter, not a hidden constant.

## 4. Placeholder gate

`release` on the 16:9 fixtures exits **1** with five blockers: abstract PDF, three QR links, replacement screenshots. `ph-poster-no` is non-blocking. Deleting a marker produces `marker_missing` instead of passing (`test_deleted_marker_is_worse_than_open`).

## 5. Claims in the README that point at code

| Claim | Where |
|---|---|
| exit codes 0/1/2 | `cli.py`, four tests in `test_cli.py` |
| 21 rules executed, 2 manual | `examples/lint_a0.json` → `summary.rules_run = 21`, `rules_manual` has R16/R17 |
| token multiset comparison | `dual.compare_texts`, `test_dual_and_placeholders` |
| measurement of colour usage | `measure.measure_pdf`, `test_measured_grey_is_caught_even_when_not_declared` |
| no autofix path | no such command exists in `cli.py`; R18 refuses the request |

## 6. Not done, and why

- **Abstract PDF never received.** The ledger's authority stops at "locatable in the poster or the memo". Sentence-level fact-checking against the abstract cannot start until the file arrives.
- **No figure detection.** `measure` deliberately does not guess figures or decorative elements from vector paths.
- **R16 / R17 are process rules** about how a report is delivered. They are listed as not machine-checked rather than marked green.
- **Whitespace is measured by pixels**, not by layout boxes: it is a guardrail against a wall of text, not a design measurement.
- **No PDF/A or CMYK check.** Print conversion is out of scope; nothing here claims a file is print-ready.

## 7. Added in 0.2.0 (checked on 2026-12-05)

| Check | Result |
|---|---|
| `pip install .` into a clean venv, then `sourcebound --version` and `python -m sourcebound --version` | both print `sourcebound 0.2.0`; the console entry point works |
| Starter pack on the synthetic document (`tests/test_starter.py`, 8 tests) | baseline passes with no layout spec; injected self-praise / proof wording / citation / unbound sentence each fire their own rule; release stays blocked on the declared gap |
| `init --baseline <pdf>` (`tests/test_pdf_init.py`, 4 tests) | claims built from reading order; spans re-read through the extractor; a corrupt PDF exits 2 |
| Regression after the changes | A0 lint still PASS (0 errors, 2 warnings); `verify` on the two real PDFs still reports identical token multisets |

One real defect was found and fixed while adding the PDF-baseline tests: in a single-column PDF every text block shares the same centre x, and the column-clustering sort fell through to comparing block dicts (`TypeError`). The sort now uses the centre as its only key; ties keep page order because Python's sort is stable. The three-column poster never exposed this because its column centres differ.

## 8. Added 2026-12-22 (unreleased)

| Check | Result |
|---|---|
| `ledger check` on a freshly built fixture ledger (`tests/test_ledger_check.py`, 7 tests) | 77 span(s) checked, 0 issue(s), SPANS OK; edited text reports `text_mismatch` and exits 1; a deleted source reports `missing_file`; all drift kinds plus malformed spans are reported without crashing; relative paths resolve against `--root` |
| PDF-backed span re-check (`tests/test_pdf_init.py`) | a ledger built from a PDF passes `ledger check` through the same column-aware extractor; 5 PDF tests skip without pymupdf |
