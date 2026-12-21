# Roadmap

Ordered by what blocks real use, not by what is fun to build. Items are added only when there is a concrete need behind them; nothing here is a promise of a date.

## Waiting on materials (owner: the author)

These gate the AILEM submission itself and the R01w warning count (66 of 77 claims currently trace only to the poster):

1. Abstract PDF — the final basis for every academic fact on the poster.
2. Three real QR targets (notebook templates, lesson plan, abstract + contact).
3. Real Wolfram notebook screenshots (≥300 dpi) to replace Fig. 1 and Fig. 3.
4. Official poster guidelines + assigned Poster No.
5. Current Erasmus+ disclaimer template, for a verbatim re-check.

## Planned tool work

- **A second real rule pack** (candidate: an AI-in-higher-education policy document), to prove the pack format generalises beyond posters. Blocked on receiving the source document; the synthetic starter pack is the interim proof.
- **`verify` for DOCX/HTML pairs**: `dual.extract` already reads HTML; DOCX would need a dependency decision (the no-runtime-dependency rule stays).
- **Receipt JSON alongside HTML**, so a CI job can archive machine-readable provenance without parsing HTML.
- ~~**Span re-verification command** (`ledger check`)~~ — implemented (unreleased): re-reads every recorded span, reports drift kinds, exit 0/1/2, `--root` for relative paths.

## Explicitly not planned

- Autofix / rewriting text to pass checks (R18 exists because that is the wrong job).
- Semantic entailment scoring by an LLM judge: the tool's contract is determinism; a judge score is a different product.
- Figure/decoration detection from vector paths: guessing is the failure mode this tool refuses.
