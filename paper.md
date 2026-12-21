---
title: 'sourcebound: a provenance and drift gate for verifiable deliverables'
tags:
  - Python
  - provenance
  - reproducibility
  - academic writing
  - evaluation
authors:
  - name: Jin Xi
    affiliation: 1
    orcid: 0009-0003-2131-501X
affiliations:
  - name: Zhengzhou University, China
    index: 1
date: 6 December 2026
bibliography: paper.bib
repository: https://github.com/momenhanyhisin-cloud/sourcebound
archive: https://doi.org/10.5281/zenodo.24911930
---

# Summary

`sourcebound` is a command-line tool that compiles a set of source materials into a
deliverable and stops the deliverable from drifting away from those materials. Most
provenance and citation-checking tools ask one question: *is there a citation, and does
it support the sentence?* `sourcebound` adds a second question that those tools do not
model: *is any sentence saying something this project is forbidden to say?* The forbidden
list is data, not a style guide — it is a rule pack the linter executes, and a violation
fails the build.

The tool has five layers, each usable on its own. (1) A **claim ledger** (`init`) splits an
approved baseline into sentence-sized claims and records, for each, the source file, the
character span and the line where it can be found; a sentence with no claim is *unbound*
and fails the lint. (2) A **drift linter** (`lint`) executes a parameterised rule pack
covering banned quantifiers, brand names, invented citations, term drift, self-praise,
page geometry, font floors, contrast ratio, palette membership and word budgets, emitting
human-readable Markdown and machine-readable JSON with exit codes 0/1/2. (3) A
**placeholder contract** (`release`) keeps the release gate closed while any blocking gap
is open or a declared marker has been quietly deleted. (4) A **dual-layout consistency**
check (`verify`) compares the token multisets of two layouts of the same content, so
re-flowing is allowed but retyping is not. (5) A **span re-verification** command
(`ledger check`) re-reads every recorded source span and reports whether it still
resolves, catching a source that was edited after the ledger was built. A `measure`
command reads a rendered PDF and
reports page size, font-size histogram, text colours and whitespace share. The package is
pure Python (≥3.10) with no runtime dependencies; PDF reading and measuring use `pymupdf`
as an optional extra.

# Statement of need

Computational and written research alike suffer from a gap between what a result claims
and what its sources actually license. Reproducibility guidance stresses that data, code
and workflows must be shared and citable so that findings can be regenerated
[@stodden2016], and provenance standards such as W3C PROV formalise *what influenced an
artifact* [@moreau2013]. In natural-language processing, a parallel concern is that
evaluation itself can be invalid: benchmarks saturate and scores stop measuring the
ability they name [@bowman2021]. These lines of work share a premise — a conclusion should
be traceable to evidence — but they leave a practical gap for authors of constrained
deliverables (conference posters, camera-ready papers, regulated reports): there is no
lightweight gate that checks, sentence by sentence, both that every claim is *locatable*
in an approved source and that no sentence *violates a project-specific prohibition*.

`sourcebound` fills that gap. It was built for a real job: an academic conference poster
whose author had explicit prohibitions (no statistical claims, no brand names, no new
citations, fixed font floors and palette) and no way to check a 700-word artwork against
them other than reading it again. Encoding those prohibitions as a data-defined rule pack
turns "read it again" into a build step that fails on violation. Crucially, the tool is
honest about its own limits: token comparison is lexical, word budgets are heuristic, and
nothing in it verifies that a claim is *true* — only that it is locatable and permitted.
That distinction is the point, and it is stated in the documentation rather than hidden.

# State of the field

`sourcebound` complements rather than replaces existing tooling. Citation-support and
fact-verification systems check whether evidence entails a claim; provenance frameworks
[@moreau2013] record derivation; reproducibility principles [@stodden2016] and
evaluation-validity critiques [@bowman2021] argue for auditable pipelines. `sourcebound`
operates at the deliverable boundary: it binds each sentence to a source span, executes a
project's own written prohibitions as data, and gates release on open gaps. To the
author's knowledge no widely used open-source tool combines a per-sentence claim ledger,
a data-defined prohibition linter and a dual-layout word-identity check in one
zero-dependency package; this claim is scoped to the author's survey and is open to
correction during review.

# Functionality and usage

Installed with `pip install .`, the tool exposes a single `sourcebound` command. An
end-to-end run on the bundled fixtures (the author's own conference materials, included so
the checks can be reproduced) is:

```bash
sourcebound init --baseline fixtures/ailem2027/a0_reading.txt \
  --source fixtures/ailem2027/handover_memo.txt --out ledger.json
sourcebound lint --text fixtures/ailem2027/16x9_reading.txt \
  --ledger ledger.json --rules rules/ailem2027.json \
  --layout fixtures/ailem2027/layout_16x9.json \
  --placeholders fixtures/ailem2027/placeholders.json
sourcebound verify --left AILEM2027_Poster_A0.pdf --right AILEM2027_Poster_16x9.pdf --geometry
sourcebound release --text fixtures/ailem2027/16x9_reading.txt \
  --ledger ledger.json --rules rules/ailem2027.json \
  --placeholders fixtures/ailem2027/placeholders.json   # exits 1 while gaps are open
```

The bundled AILEM rule pack wires 23 rule identifiers, of which 21 are machine-checked;
two process conventions are reported as *not machine-checked* rather than silently counted
as passing. On the author's poster the two layouts are proven word-identical by token
multiset comparison, and the fact that 66 of 77 claims trace only to the baseline is
surfaced as a standing warning, not suppressed. A neutral `rules/starter.json` and a
synthetic, clearly labelled `fixtures/starter/` example let other projects adopt the tool
without inheriting one project's prohibitions.

# Quality control

The repository ships 101 unit tests, including true negatives on the real artwork and true
positives on injected violations, run on every push by GitHub Actions continuous
integration. Data fixtures are pinned by SHA-256 checksums. The software is released under
the MIT licence, is installable from source with `pip`, and documents its exit-code
contract (0 pass, 1 violation or blocking placeholder, 2 bad input) and its honest limits
in the README. Version 0.2.0 is archived at
https://doi.org/10.5281/zenodo.24911930 (concept DOI 10.5281/zenodo.24911929), so the
exact code this paper describes stays retrievable even if the repository is rewritten
later.

# Acknowledgements

The tool was developed while preparing the author's materials for the AILEM 2027
conference (University of Osijek, Croatia). The AILEM fixtures are the author's own
conference materials; the starter fixtures are synthetic and labelled as such.

# References
