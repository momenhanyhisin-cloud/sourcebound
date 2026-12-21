# Direction of drift: what grammaticalisation lets a linter assume, and what it forbids

Status: design note and one proposed rule (M13). No rule pack changes, no new
number. It adds a direction prior to `claim-migration` and a boundary reanalysis
rule that token comparison cannot see.

Source: a third-party exam-revision outline of the *Lìlùnxué Gāngyào* system
(Yè Fèishēng and Xú Tōngqiāng), 3 pp., annotated by hand and exported from a BOOX
device. Not the textbook. Terms are named, not quoted; claims about them are
`[transcribed]` with weak evidence strength and are not collated against the
original page. The mapping to sourcebound is `[inference]`.

## 1. Two mechanisms, one of them directional

The outline gives three mechanisms of language change: **analogy**, **structural
reanalysis**, and **grammaticalisation**. Only the third is claimed to be
directional, and the direction is stated as a chain:

```
content word  →  grammatical word  →  clitic  →  inflection
```

The criterion at each step is loss of independent syntactic position and loss of
lexical meaning. In the standard formulation the chain runs one way; the reverse
(degrammaticalisation) exists but is rare and contested.

`docs/claim-migration.md` already lists hedge loss and causal upgrade as
migration phenomena. What it does not have is a stated expectation about which
direction is common. That is what the chain supplies — a **prior**, not a law.

## 2. The prior, stated so it can fail

If weakening during summary and rewriting runs in the same direction as
grammaticalisation (content → function, strong → weak), then:

- **Forward drift** — a strong assertion becomes hedged, a sourced number becomes
  unsourced — should be common.
- **Reverse drift** — a hedge becomes a strong assertion, a hedge becomes a
  causal claim — should be rarer.

This is testable on material sourcebound already handles: pairs of an approved
baseline and a derived summary. Measure the ratio of forward to reverse drifts.
If reverse drift is not rare, the prior fails and must not be used.

Two things follow for the linter, and they are different in kind.

**As a severity weight, the prior is usable now.** If reverse drift is rarer, then
when it does occur it is more likely to be an authored change than a compression
artefact. The same rule id should therefore carry a higher severity when the
direction is reverse. This is a one-line change to a severity field, and it is
reversible by editing the pack.

**As a decision rule, the prior is not usable.** Absence of evidence for
degrammaticalisation is not evidence of absence, and a claim that moved from a
weak form to a strong one might simply be quoting a later, more definite version
of the same finding. A linter that reports \"this is reverse drift, therefore the
derived text is wrong\" would be wrong about the text and wrong about the
linguistics.

The distinction is the same one `DESIGN.md` makes about rules being data: the
pack can encode an expectation, the code must not pretend the expectation is a
finding.

## 3. Structural reanalysis: a rule token comparison cannot reach

The second mechanism is the more useful one for this repository, and it is a gap
in M7–M12.

**Reanalysis** is the same string of forms being re-cut with new boundaries. The
standard example: *把* moves from a verb of holding to a disposal preposition, and
what changes is not only its word class but the boundary of the object that
follows it. Analogy changes forms toward a pattern; reanalysis changes where the
seams are.

The provenance analogue is exact and currently invisible:

> Baseline: *\"On the 105-paper arXiv set, method A's recall exceeded method B's.\"*
> Derived:  *\"Method A's recall exceeded method B's.\"*

Every word survives. Token multisets differ by three words, which `verify` will
report as a difference, and a reader comparing the two sentences will see a
deletion. What actually happened is that a **scope** was deleted: the claim went
from conditional to unconditional. That is not a wording change, it is a change
of what the sentence asserts, and no current rule tests for it.

### Proposed M13: scope reanalysis

Detect the case where a restricting expression is present in the source and
absent in the derived sentence, while the derived sentence's main predicate is
unchanged.

| element | Chinese cues | English cues |
| --- | --- | --- |
| scope restrictor | 在……上／中、对于、就……而言、当……时、就……来说 | on/in/among…, for…, in the case of…, when…, as measured by… |

Procedure:

1. Locate the main predicate of both sentences (reuse the existing claim
   segmentation).
2. If the predicates match and the source carries a restrictor that the derived
   sentence lacks, raise M13.
3. Severity depends on whether the derived text is published where the scope
   mattered: a number reported without its population is a hard error, the same
   number without a study-year qualifier is a warning.

Two properties this rule needs, and both are learnable from the existing code:

- **The rule must fail closed on parser doubt.** If the main predicate cannot be
  matched, do not raise. An unmatched predicate is not evidence of a missing
  scope.
- **The report must quote both sentences.** M13's finding is about a difference
  in boundaries, which cannot be argued from counts. It has to be shown.

M13 is a proposal. It is not implemented, no fixtures exist, and its false
positive rate is unknown — the obvious false positives are sentences that
legitimately dropped a scope because the surrounding text supplies it. That case
is why the rule needs a document-level check before it can be more than a warning.

## 4. What this note does not claim

- It does not claim the direction prior holds. It states what would falsify it
  and asks for the measurement before the weight is tuned.
- It does not claim `把`-style reanalysis and quote-scope loss are the same thing.
  They are structurally analogous, which is enough to propose a rule and not
  enough to claim a shared mechanism.
- It does not claim M13 catches paraphrase. A summary that rephrases the
  restriction into another clause (\"the comparison used 105 papers; A's recall
  was higher\") keeps every element and defeats a presence/absence test. That is
  the same lexical wall `verify` already documents.
- The source is a revision outline, not the textbook. Nothing here should be
  cited from this repository as a statement about grammaticalisation theory.

## 5. Where this connects

- `docs/claim-migration.md` — hedge loss and causal upgrade; this note adds a
  direction prior and a severity asymmetry.
- `docs/discourse-provenance.md` — M7–M12; this note proposes M13 as the
  boundary-level sibling of M8 (nucleus/satellite promotion).
- `docs/verification_report.md` and `verify` — both compare tokens. Structural
  reanalysis is the named case that token comparison provably cannot see, which
  is worth one line in the limits section rather than a new claim.
