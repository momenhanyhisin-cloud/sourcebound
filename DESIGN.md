# Design

## 1. The problem this actually solves

A poster is a small deliverable with an unusual property: almost every sentence in it is a claim about someone's research, and the author has already written down, in prose, which claims are forbidden. "Only preliminary qualitative observations." "No brand names." "Do not add citations." "The QR slots stay placeholders." Those sentences live in a memo. The artwork lives in a PDF. Nothing connects them, so the connection is re-made by reading, and reading is where drift happens.

sourcebound connects them mechanically: **claims are located, prohibitions are executed, gaps are objects, two layouts are compared.**

## 2. Patterns lifted from the source materials

Each pattern below is named, given its origin in the materials, and given the condition under which it is considered satisfied.

### P1 · Atomic claim with a locatable span

- Source: the handover memo, section 1, rule "all facts must come from the abstract or confirmed materials", plus the memo's own habit of writing `(memo 4.3)` next to frozen wording.
- Input: an approved baseline document; a candidate deliverable.
- Output: `{id, text, source_ref, source_span{file,start,end,line}, status, also_in}`.
- Satisfied when: re-reading the span returns the claim text (test: `test_ledger.test_span_really_points_at_the_text`).
- Failure signal: a sentence in the candidate that maps to no claim (R01).

### P2 · Negative list as executable data

- Source: memo section 1, nineteen numbered prohibitions written for a human to obey.
- Input: a rule pack (JSON) naming rules, parameters, anchors, palette, floors.
- Output: findings with rule id, severity, location, excerpt, suggested fix.
- Satisfied when: each prohibition has a parameterised check and at least one test that fires it.
- Failure signal: a rule id declared in the pack with no implementation — treated as exit code 2, not skipped (`test_cli.test_pack_declaring_an_unknown_rule_is_an_input_error`).

### P3 · Declared gap instead of guessed value

- Source: memo section 5, "P0 list: abstract PDF, three QR links, notebook screenshots, poster number", and the memo's instruction that the QR codes must not be invented.
- Input: a placeholder registry with an owner question and a blocking flag.
- Output: a release gate that refuses exit code 0 while a blocking gap is open, and distinguishes *open* from *marker deleted*.
- Satisfied when: `release` exits 1 on the real fixtures (`test_cli.test_release_blocks_while_gaps_are_open`).
- Failure signal: an undeclared placeholder found in the text (R19).

### P4 · Two layouts, one wording

- Source: memo section 4.4, A0 and 16:9 versions that must differ only in arrangement.
- Input: two artifacts, PDF or text.
- Output: token-multiset diff, plus page geometry.
- Satisfied when: `verify` reports identical multisets for the delivered pair.
- Failure signal: one changed word produces one missing and one extra token (`test_dual_and_placeholders.test_one_word_change_is_caught`).

### P5 · Measurement instead of assertion

- Source: memo section 4.4 font floors and section 1 palette rule, which are stated as numbers that someone has to *hold* the artwork to.
- Input: a rendered PDF.
- Output: page size, font-size histogram, colour usage shares, whitespace share.
- Satisfied when: the spec fed to the linter carries `colours_by_usage` measured from the artifact, so a fourth colour cannot hide.
- Failure signal: the measured grey `#4A4A4A` at 29% of text, flagged by R12 in `examples/lint_a0.md`. This is a real deviation in the delivered artwork, not a test fixture.

## 3. Two engineering decisions worth naming

**Reading order before everything else.** `pdftotext -layout` preserves the visual grid, which interleaves the columns of a three-column poster: a sentence from column one is interrupted by a line from column two. Every downstream check then fails on text that is plainly present. `dual.extract_pdf_reading_order` clusters blocks into columns by horizontal position, reads each column top to bottom, and emits full-width blocks (headers, footers) separately. Without this, a required-sentence check produced false "missing" findings on both posters.

**Whole-word sequence matching with a gap budget.** Even in reading order, a sentence can be split by a figure caption sitting between two of its lines. `textutil.ordered_contains` requires the words of a sentence to appear in order with at most N foreign words between neighbours. Exact substring search fails on the real artwork; a fuzzy similarity score would accept paraphrases. The gap budget rejects both failure modes: `test_textutil.test_interleaved_column_noise_tolerated` and `test_textutil.test_paraphrase_rejected` pin the two ends.

## 4. What the tool refuses to do

- It does not rewrite text to pass its own checks. There is no autofix, and R18 refuses requests to rewrite for plagiarism or AI-detection evasion.
- It does not decide whether a claim is true. A claim is `verified` when it is *locatable*, which is a different and weaker property. R01w exists precisely to keep that difference visible.
- It does not assign font roles from a histogram. Deciding that 27.9pt is "body" and 21.9pt is "caption" is an editorial judgement; `measure` prints the histogram and the human writes the four roles.
- It does not report R16 and R17 as passed. Process conventions are listed under *not machine-checked*.

## 5. Data flow

```
materials ──init──> ledger.json ─┐
rule pack ───────────────────────┼──lint──> findings ──> exit 0/1
layout spec (measured) ──────────┤                    └─> receipt.html
placeholder registry ────────────┘
                 └──release──> gate (open gaps block the release)

artifact A ─┐
artifact B ─┴──verify──> token multiset diff
```

## 6. Extension points

- A new prohibition: add a rule function to `rules_builtin.REGISTRY`, expose its parameters in the pack, add the id to `rules`, add one true-positive test. A rule with no test is a rule the README may not claim.
- A new project: copy the pack, rewrite every parameter, keep the schema. The rule pack is the project's prohibitions, not a shared style guide.
- A second artifact family (slides, abstracts): `dual.extract` is the only place that knows about file types.