# Discourse provenance: what a claim does when it moves

This note extends `docs/claim-migration.md` (M1–M6) with a discourse layer. It is a proposal, not an implemented rule pack. It adds no new test and no new measured result.

## Why the discourse layer is needed

The existing migration note tracks hedge loss and causal upgrade. Those are two ways a claim can gain strength when it moves from an abstract to a full text, a poster, or a summary. *Speech and Language Processing* (3rd ed. draft, Jurafsky & Martin, 2026-01-06) points to four more properties that a claim can lose or gain without changing any single word:

- **Discourse role.** In Rhetorical Structure Theory, a text is a tree of nuclei and satellites: the nucleus carries the main contribution, the satellite supplies background, evidence, or qualification (SLP3 ch. 24, PDF pp. 561–563).
- **Coherence relation.** PDTB labels relations between spans, including explicit connectives and implicit relations; a causal relation can be implicit (ch. 24, pp. 563–564).
- **Argumentative role.** Argument mining distinguishes claims, premises, and SUPPORT/ATTACK links (ch. 24, pp. 575–576).
- **Scientific argumentative zone.** Argumentative zoning marks parts of a paper as aim, own method, own result, gap, support, or antisupport (ch. 24, p. 577).

A sentence can be a satellite in the source and become the headline in a summary. It can be a premise in the source and be quoted as a finding. It can be an ATTACK in the source and be quoted as SUPPORT. These are provenance failures even when the lexical overlap is high.

## Proposed fields

Add these to the ledger record for every claim:

| Field | Values | Why |
|---|---|---|
| `attribution` | `author`, `cited_source`, `unknown` | who is committed to the claim |
| `discourse_role` | `nucleus`, `satellite`, `unclear` | whether the source treats it as main or supporting |
| `coherence_relation` | `evidence`, `reason`, `contrast`, `background`, `attribution`, `other` | how the source links it to its neighbours |
| `argument_role` | `claim`, `premise`, `support`, `attack`, `unclear` | what the source is doing with it |
| `entity_chain` | list of entity IDs / surface forms | whether the same referent travels |
| `time_anchor` | ISO date or `unresolved` | whether relative time can be compared |

These fields are descriptive. They do not by themselves decide whether a migration is a violation.

## Proposed migration types M7–M12

| ID | Name | Trigger | Why it matters |
|---|---|---|---|
| M7 | Attribution loss | source has `cited_source`, target has `author` or no attribution | a reported claim becomes the author's own claim |
| M8 | Role promotion | source `discourse_role=satellite`, target `nucleus` | background/qualification becomes a headline |
| M9 | Argument reversal | source `attack`, target `support` | the direction of the argument flips |
| M10 | Relation upgrade | source `background` or `evidence`, target `reason`/causal | a correlation or support becomes a causal claim |
| M11 | Entity-chain break | source entity chain and target mention no longer resolve to the same referent | the claim is about a different entity |
| M12 | Time-anchor loss | source has a resolved date, target drops it or compares across anchors | a time-bounded claim becomes a timeless one |

M10 overlaps with M3/M4 in the existing migration note. The distinction is that M10 can be triggered by discourse structure even when no causal connective is added: an implicit relation in the source is rewritten as an explicit causal relation.

## How to test the proposal before implementing it

1. Take 20 claim pairs that the current pack already treats as valid migrations (abstract → summary, abstract → poster).
2. Have two coders label the six fields above on both sides.
3. Compute agreement per field. If a field cannot reach acceptable agreement, do not turn it into a rule; keep it as a display-only annotation.
4. For the fields that agree, count how often M7–M12 fire. Report precision on a small adjudicated sample, not a recall claim.
5. Only then add a rule pack. Keep it opt-in; do not change `rules/ailem2027.json` or `rules/starter.json` by default.

## Boundary

- The textbook's discourse models are English-centric. PDTB and RST annotation guidelines are not directly portable to Chinese without a new annotation study.
- The fields are about what the source text does, not about whether the claim is true.
- A role promotion is not always a violation: an abstract is supposed to promote the main result. The rule should flag **unlicensed** promotion, where the source marked the sentence as background or limitation. That decision belongs to the project's rule pack, not to the field itself.

## Source

Jurafsky, Daniel, and James H. Martin. *Speech and Language Processing*. 3rd ed. draft, 2026-01-06, ch. 24 (pp. 561–577). Page numbers are PDF pages. Nature: `[original]` for RST/PDTB/argument mining definitions; `[proposal]` for M7–M12. Evidence strength: moderate for the descriptive fields, weak for the untested rule triggers.