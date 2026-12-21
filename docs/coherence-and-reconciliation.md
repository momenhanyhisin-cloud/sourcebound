# Aggregation is a provenance problem: coherence, as-of dates, and why top-down is biased

Status: design note with one proposed rule (R20, arithmetic coherence) and one
proposed ledger field (`as_of`). No rule pack changes, nothing is implemented.

Source: Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed.,
Chinese translation (372 pp., PDF; preface: online edition updated 2026-11-19,
accessed 2026-12-07). I read the translation, not collated against the English
original. Book claims are `[transcribed]`; the mapping to sourcebound is
`[inference]`. `K…` are entries in my knowledge log; page numbers are PDF pages
(printed = PDF − 11).

## 1. The book's object, in one paragraph

A hierarchical series has a summing matrix `S`: the bottom-level series `b_t`
add up to every upper level, `y_t = S b_t` (K238, p.297). A forecast is
**coherent** when it satisfies the same aggregation. Independently produced
"base forecasts" at each level are almost never coherent; the habit of deriving
all levels from one is the old family of methods — bottom-up, top-down (three
variants), and middle-out (K239, p.293). The book's judgment on top-down is
unusually sharp: **every top-down method is biased, even when the base forecasts
are unbiased** (K240, p.298). The general fix is reconciliation: keep every base
forecast and adjust them with a mapping matrix, `ỹ = S G ŷ`, choosing `G` so that
the coherent forecasts are as accurate as possible (MinT, p.299).

## 2. Why this is a provenance note and not a detour

sourcebound already enforces one aggregation relation without naming it: the
**claim ledger**. A deliverable sentence must be locatable in a source with a
character span; a sentence with no claim is *unbound* and fails R01. That is a
bottom-up structure: atomic spans first, aggregate claims second. What the book
adds is the shape of the failure modes once numbers start appearing at more than
one level.

## 3. Three places where aggregation enters sourcebound

### 3.1 A total and its parts in the same deliverable

A poster says both "77 claims" and the breakdown "66 trace to the poster, 11 to
the abstract". These two numbers live in different sentences, in different
ledger rows. If they do not sum, both can still be "bound" to a source span and
still be false together.

**Proposal R20 — arithmetic coherence (a warning, not an error).** When two or
more ledger claims state quantities in the same unit and one of them carries a
total marker ("共", "合计", "total", "in all"), check that the parts sum to the
total within rounding tolerance. Record the summing relation, do not infer it.
Three limits from the book's own definition:

- the relation must be the aggregation that actually produced the numbers, not
  one we find convenient: only additive counts and sizes qualify; rates,
  averages and overlapping categories do not (summing percentages is the classic
  fake coherence check);
- a missing part is not a zero: if a category may have been omitted, the check
  fires a warning ("incomplete breakdown?"), not a verdict;
- if the total is marked `inferred` or `placeholder`, R20 should stay silent —
  the ledger already says the number is not verified.

This is deliberately outside the existing 23 rules. R20 checks the relation
between two claims, not a phrase pattern in one.

### 3.2 Top-down rewriting is the biased direction

Writing an abstract, an executive summary or a poster from a full text is a
top-down operation: one takes the top-level claim ("the method improves
accuracy") and distributes it downward into the sub-claims that should support
it. The book's result says that this allocation inherits a bias even if the
top-level claim is accurate. The bottom-up direction — every sub-claim checked
against its own span, then summed — is the one sourcebound's ledger already
implements.

**Recommendation (no code change):** a numeric total may enter the ledger only
if its atomic parts are in the ledger, or if it is explicitly marked
`placeholder`/`inferred`. In `docs/claim-migration.md` terms this is one more
migration for the list: *aggregate inherited from a parent without its parts
enumerated*. It is not added to that list here; it is noted as a candidate.

### 3.3 Two levels give two numbers: reconcile on the record

When a summary claim and a full-text claim state different values for the same
quantity, the base claims are incoherent. The book's MinT answer is a weighted
compromise between the levels. For provenance the right analogue is weaker and
more useful: record both as base claims, and record a **reconciliation note** —
which one governs and why (the primary source, the later version, the more
precise count). Do not average them, because the average of two traceable
numbers is a number with no source.

## 4. As-of dates: ex-ante and ex-post (K231, p.168; K233)

The book separates a forecast made with information available at the time
(ex-ante) from one that uses the future values of the predictors (ex-post). The
warning is that the ex-post number is not a real forecast even when it looks
better.

Mapping. A claim is verified against the source text as it existed when the
claim was approved. If the source is revised, the same sentence can become
untraceable without anyone editing the deliverable. Proposal: record `as_of`
(source version or date seen) on each ledger claim. This is a field, not a rule
— the linter cannot know which revisions happened.

## 5. What this note is not

- It is not an implementation: R20 and `as_of` are proposals, and R16/R17
  remain the only process conventions reported as not machine-checked.
- It does not import forecasting models. MinT needs a covariance estimate that
  sourcebound has no business computing; the mention is to explain why a
  top-down total is suspect, not to install reconciliation.
- Nothing here verifies that a claim is *true*; a coherent set of numbers can be
  coherently wrong.

## References

- Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and
  Practice* (3rd ed.). OTexts. Chinese translation read, 372 pp. `[transcribed]`
- Internal: `K195–K244` knowledge log; `docs/claim-migration.md`;
  `docs/discourse-provenance.md`; `docs/agent-provenance.md`.