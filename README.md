# sourcebound

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.24911930-blue)](https://doi.org/10.5281/zenodo.24911930)

Compile a set of source materials into a deliverable, and stop the deliverable from drifting away from those materials.

Most provenance tooling asks one question: *is there a citation, and does it support the sentence?* sourcebound asks a second question that those tools do not model: **is any sentence saying something this project is forbidden to say?** The forbidden list is data, not a style guide — it is a rule pack the linter executes, and a violation fails the build.

It was built for one real job: an academic conference poster whose author had 19 explicit prohibitions (no statistical claims, no brand names, no new citations, no live QR links until the links exist, fixed font floors, fixed palette) and no way to check a 700-word artwork against them other than reading it again.

```
$ sourcebound lint --text poster.txt --ledger ledger.json --rules rules/ailem2027.json \
                   --layout layout_a0.json --placeholders placeholders.json
**Result: PASS** — 0 error(s), 2 warning(s), 21 rule(s) executed.
```

## What it does

Five layers, each usable on its own:

1. **Claim ledger** (`sourcebound init`). Splits an approved baseline into sentence-sized claims and records, for each one, the file, the character span and the line where it can be found. The baseline can be plain text or a PDF — PDFs are read through the column-aware extractor, so the approved artwork itself can be the baseline. Status is one of `verified` / `placeholder` / `inferred`; a sentence with no claim is *unbound* and fails R01. The ledger also records whether the highest-priority source saw the claim, which is how "verified only against the baseline" becomes a countable number instead of a feeling.
2. **Drift linter** (`sourcebound lint`). Executes a rule pack: banned quantifiers, brand names, invented citations, anchor whitelists, term drift, self-praise, page geometry, font floors, contrast ratio, palette membership, figure and word budgets, QR-slot discipline, undeclared placeholders. Human-readable Markdown, machine-readable JSON, exit code 0 / 1 / 2.
3. **Placeholder contract** (`sourcebound release`). Every gap is declared with an owner question and a `blocking` flag. A blocking gap — or a marker that was quietly deleted — keeps the release at exit code 1.
4. **Dual-layout consistency** (`sourcebound verify`). Two layouts of the same content must carry the same words. Token multisets are compared after repairing line-break hyphenation, so re-flowing is allowed and retyping is not.
5. **Span re-verification** (`sourcebound ledger check`). Re-reads every recorded source span and reports `text_mismatch`, `out_of_range`, `missing_file`, `unreadable_file`, or `line_mismatch`; exit 0 when all spans resolve, 1 when the ledger has drifted. Relative paths resolve against `--root` (default: current directory). It is read-only and does not modify the ledger.

Plus `sourcebound measure`, which reads a rendered PDF and reports the page size, the font-size histogram, the colours actually carrying text, and the whitespace share — so the linter can be pointed at the artwork instead of at a stale JSON description of it.

## Install and run

Python 3.10+, no runtime dependencies. PDF reading and measuring need `pymupdf`; nothing else does.

```bash
git clone https://github.com/momenhanyhisin-cloud/sourcebound
cd sourcebound
pip install .                 # installs the `sourcebound` command
sourcebound --help
# or run from the checkout without installing:
PYTHONPATH=src python3 -m unittest discover -s tests -t tests   # 107 tests
PYTHONPATH=src python3 -m sourcebound --help
```

End-to-end on the bundled fixtures (both posters, the handover memo, the rule pack):

```bash
export PYTHONPATH=src
python3 -m sourcebound init --baseline fixtures/ailem2027/a0_reading.txt \
    --source fixtures/ailem2027/handover_memo.txt --out /tmp/ledger.json
python3 -m sourcebound lint --text fixtures/ailem2027/16x9_reading.txt \
    --ledger /tmp/ledger.json --rules rules/ailem2027.json \
    --layout fixtures/ailem2027/layout_16x9.json \
    --placeholders fixtures/ailem2027/placeholders.json
python3 -m sourcebound ledger check --ledger /tmp/ledger.json
python3 -m sourcebound numeric --text fixtures/numeric/report.txt \
    --records fixtures/numeric/records.json --strict
python3 -m sourcebound verify --left ../ailem2027/AILEM2027_Poster_XinJian_A0.pdf \
    --right ../ailem2027/AILEM2027_Poster_XinJian_16x9.pdf --geometry
python3 -m sourcebound release --text fixtures/ailem2027/16x9_reading.txt \
    --ledger /tmp/ledger.json --rules rules/ailem2027.json \
    --layout fixtures/ailem2027/layout_16x9.json \
    --placeholders fixtures/ailem2027/placeholders.json      # exits 1: gaps are open
```

## Use it on your own project

The AILEM pack is one project's prohibitions, not a template to trust blindly. To start a new project:

1. Copy [`rules/starter.json`](rules/starter.json) — a minimal, project-neutral pack (unbound sentences, proof wording, new citations, self-praise, evasion requests, undeclared placeholders; no layout rules).
2. Write your prohibitions down in prose first, then transcribe each one into a parameter block. Anything you cannot express stays on the record as unchecked — never silently dropped.
3. Build the ledger from your approved document (text or PDF) and lint the candidate.

A worked minimal example lives in [`fixtures/starter/`](fixtures/starter/README.md). Its "branch library pilot" is **synthetic**, written for the tests, and labelled as such — unlike the AILEM fixtures, which are the author's real materials.

## Family facade (auditkit)

`python -m sourcebound.auditkit --root <dir-with-sibling-repos>` runs each present family
repository's own unittest suite and prints one provenance-stamped report (family sha256).
Repositories that are not installed are reported as `absent` and never counted. Exit codes
0 / 1 / 2 as above. See [`docs/auditkit.md`](docs/auditkit.md).

## Exit codes

| code | meaning |
|---|---|
| 0 | every executed check passed |
| 1 | at least one violation, or a blocking placeholder |
| 2 | bad input: missing file, malformed pack, rule declared without an implementation |

## Rules

23 identifiers are wired; R16 and R17 are process conventions and are reported as *not machine-checked* rather than silently counted as passing. R01–R08, R15 and R18–R19 concern content; R09–R14 concern layout. See [`rules/ailem2027.json`](rules/ailem2027.json) for the pack built from the handover memo and [`DESIGN.md`](DESIGN.md) for why the rules are data instead of code.

Two rules are deliberately weakened in that pack, and the pack says so: `severity_overrides` demotes R12 (the delivered artwork really does use a fourth grey, `#4A4A4A`, for 29% of its text) and R01w (66 of 77 claims currently trace only to the poster, because the abstract PDF has not arrived). A linter that hid those two facts by tuning thresholds would be worse than no linter.

### Versioned packs: v1 and v2 of the same poster

A pack is a snapshot of what a project forbade on one day. When the requirement moves, the pack has to move with it — and the move has to leave a mark. [`rules/ailem2027_v2.json`](rules/ailem2027_v2.json) is v1 plus an `amendments` array: five entries, each naming the rule, the old and new value, the reviewer comment that authorises it, and what would have to become true for it to be tightened again. Read a PASS from v2 together with its amendments, never instead of them.

The v2 pack reports the revised artwork as PASS with 9 warnings. Four are font-floor deviations, and the pack deliberately does not hide them: the floors stay at the v1 values and A5 demotes the finding to a warning, so `33.0 / 14.6 / 9.9 / 7.1 pt` against `38 / 17 / 11 / 8.5 pt` is counted, reported and carried into the receipt. The same pack, pointed at a text with a banned quantifier, an unproven effect size, an unapproved citation and the evidence sentence deleted, returns 6 errors — the amendments changed wording and budgets, not the checks.

A design note on **claim migration** — provenance when a claim moves from an abstract to a full text or a summary, including hedge loss and causal upgrade — is in [`docs/claim-migration.md`](docs/claim-migration.md). It is a proposal, not an implemented rule pack.

A second proposal, **discourse provenance** (M7–M12), adds the discourse layer: attribution loss, nucleus/satellite promotion, argument reversal, implicit relation upgrade, entity-chain break, and time-anchor loss. See [`docs/discourse-provenance.md`](docs/discourse-provenance.md). It is also a proposal, not an implemented rule pack.

A third proposal, **agent provenance** (R-A1–R-A5), separates tool observations from model claims and memory writes, and adds a no-bare-completion rule for statements that an action was performed. See [`docs/agent-provenance.md`](docs/agent-provenance.md). It is a proposal only.

A design note on **direction of drift** — why grammaticalisation supplies a
one-way prior for claim migration, why that prior is usable as a severity weight
but not as a decision rule, and a proposed M13 for scope reanalysis (a deleted
restrictor that token comparison cannot see) — is in
[`docs/grammaticalization-direction.md`](docs/grammaticalization-direction.md).
It is a proposal, not an implemented rule pack. Checked against the 2025 fifth
edition of *语言学纲要* on 2026-12-22: the two mechanisms (reanalysis and
analogy) and the four-stage chain are source text; the M13 rule remains a
proposal (K162–K655).

A design note on **aggregation as a provenance problem** — a proposed R20 for
checking that a total and its parts in the ledger add up, why top-down rewriting
is the biased direction, and an `as_of` field for source versions — is in
[`docs/coherence-and-reconciliation.md`](docs/coherence-and-reconciliation.md).


A note on **agent traces, parameter checks and multi-turn drift** — why a
sentence saying an action happened is not evidence, a proposed tool-span record
with `turn` and `in_domain`, why a system prompt is not an enforcement
boundary, and how the record maps onto the R-A1–R-A5 proposals — is in
[`docs/agent-tool-trace.md`](docs/agent-tool-trace.md). It is a proposal, not an
implemented rule pack.

A note on **construct provenance and annotation audit** — a second provenance chain from construct definition through dimensions, codebook, annotators, classifier, aggregation and downstream use, with draft ledger fields S-CP1–S-CP6 for AAI and PEF — is in
[`docs/construct-provenance-and-annotation-audit.md`](docs/construct-provenance-and-annotation-audit.md).
It is a design note, not an implemented rule pack.

A note on **a debiasing ledger and validation-sample provenance** — what a record must carry when an LLM-derived regressor is debiased with a small validation sample, including the model version, prompt, split rule, bootstrap scheme, coverage and unresolved limits, with a draft record shape S-DL1–S-DL5 — is in
[`docs/debiasing-ledger-and-validation-sample-provenance.md`](docs/debiasing-ledger-and-validation-sample-provenance.md).
It is a draft record shape, not an implemented rule pack.

A numeric provenance checklist — why a value must carry its domain, discretization, solver/tolerance, mode/version, uncertainty and premises, and why an under-specified number is *insufficiently specified* rather than *false* — is in [`docs/reproducibility-and-discretization.md`](docs/reproducibility-and-discretization.md). It defines ledger fields P-N1–P-N6, enforced by the opt-in `sourcebound numeric` subcommand (see `fixtures/numeric/`).

A design note on **sampling and model-run provenance** — what a stochastic or iterative run must record beyond the numeric ledger: seeds, initial states, proposal scales, chain and warm-up settings, restarts, fold assignment and preprocessing scope — is in [`docs/sampling-and-model-run-provenance.md`](docs/sampling-and-model-run-provenance.md). It is a proposal only and does not change `sourcebound numeric`.

A checklist on **training-run, numerics and evaluation provenance** — which data, seed, checkpoint state, precision, memory-saving path and evaluation mode must travel with a model number, and why a reward model or offline log is not an independent evaluation — is in [`docs/training-numerics-and-evaluation-provenance.md`](docs/training-numerics-and-evaluation-provenance.md). It proposes S-TR1–S-TR6 and changes no rule or test.

## Honest limits

- Token comparison is lexical. Reordering a clause or swapping a synonym pair for another is caught; a paraphrase that keeps every word is not a thing.
- Word budgets are heuristic: `body_exclude_patterns` removes headers, footers, captions and `In[n]` labels before counting, and the pattern list is visible in the pack.
- `measure` does not detect figures, tables or decorations; it reports page size, font histogram, colour usage and whitespace, and leaves the rest to the author on purpose.
- The rule pack encodes one project's prohibitions. It is not a general style checker, and it should not be copied into another project without rewriting the parameters.
- `R05` keys its citation allowlist by **year**. Approving one 2021 reference therefore approves any other 2021 reference; the pack records the three exact references in `amendments` so the check can be finished by eye.
- Nothing here verifies that a claim is *true*, only that it is locatable and permitted. That distinction is the point.

## Layout

```
src/sourcebound/    textutil · ledger · linter · rules_builtin · placeholder · dual · measure · receipt · numeric · cli · auditkit
rules/              ailem2027.json + ailem2027_v2.json (one project's prohibitions, as data, with an amendment log) · starter.json (neutral starting pack)
schemas/            ledger · rules · layout JSON Schema drafts
fixtures/ailem2027/ approved artwork text, memo, layout specs, placeholder registry (the ledger is built, not committed)
fixtures/starter/   synthetic minimal example for adopting the tool on a new project
examples/           lint reports and the dual-layout result, regenerated by the commands above
skills/sourcebound/ SKILL.md, agentskills.io format
tests/              107 tests: true negatives on the real artwork, true positives on injected violations
```

## Licence

MIT. The AILEM fixtures are the author's own conference materials and are included so the checks can be reproduced; the starter fixtures are synthetic and labelled as such.

## Citing this software

To point at the exact archived version:

> Jin, Xi. *sourcebound v0.2.0*. Zenodo, 7 December 2026.
> <https://doi.org/10.5281/zenodo.24911930>

The concept DOI <https://doi.org/10.5281/zenodo.24911929> always resolves to the newest
release. The archived snapshot is the source zip of tag `v0.2.0`, pinned by SHA-256 on the
Zenodo record page.
