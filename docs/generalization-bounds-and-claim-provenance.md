# Generalization bounds and claim provenance

Source: Shai Shalev-Shwartz and Shai Ben-David, *Understanding Machine
Learning: From Theory to Algorithms* (Chinese translation, 2026-12-27),
ch. 2–6, 11, 13, 26–31. PDF pages; knowledge units K995, K998, K1004, K1017,
K1026, K1069, K1078, K1085. Supporting: K1000, K1021, K1030, K1059.

Status: design note only. It adds no rule pack to `sourcebound numeric` and
changes no test or existing provenance claim.

## Why this note belongs in sourcebound

A provenance record normally answers: where did this value come from, and
what does it mean? Generalization bounds add a third question: **what exactly
does the inequality license?** Three traps recur:

1. **The bound is conditional on a theorem and its assumptions.** A finite-class
   bound `m >= log(|H|/delta)/epsilon` assumes a finite hypothesis class and
   realizability (K995); the VC bound assumes a fixed class, i.i.d. sampling,
   and a bounded loss (K1004). If the record copies the inequality but drops
   the assumptions, the provenance is incomplete.
2. **An upper bound is not an estimate.** A bound says `L_D(h) <= L_S(h) +
   epsilon` with probability at least `1 - delta`; it does not say the true
   error equals the right-hand side, nor that the bound is tight. Constants
   such as `C1`, `C2` in the VC theorem are not specified (K1004).
3. **A translation is not the original text.** This Chinese edition has 74
   pages with 77 translator notes (K1085). Some change the formula: p.315
   notes an extra factor 2 in the ridge-regression expression; p.317 notes
   that a clipping expression uses `max` where `min` is meant; p.376 notes
   that the SVD range statement should say `A^T`. A quotation that silently
   folds a translator correction into the author's sentence misstates the
   source.

The repository's `numeric` records and ledgers are about numbers tied to
sentences. A generalization bound is a different kind of object: it is a
theorem with hypotheses. It deserves its own fields.

## Proposed record fields (S-GB1–S-GB4)

These are proposed metadata fields for a sourcebound-style record when the
claim involves a sample complexity or generalization bound. They are not
implemented in a rule pack.

| Field | What it records | Example |
|---|---|---|
| **S-GB1 theorem and statement** | Book theorem/lemma number, the exact inequality, and whether it is an upper or lower bound | "Thm 6.8 (upper bound), `m = O((d + log(1/delta))/epsilon^2)`" |
| **S-GB2 assumptions** | i.i.d. or not; bounded loss; realizability; fixed class vs data-dependent selection; convex/Lipschitz/smooth constants | "0-1 loss in [0,1]; i.i.d.; fixed H before S; VCdim(H)=d" |
| **S-GB3 direction and constants** | What is being bounded (risk minus empirical, or ERM minus best in H); whether constants are explicit; δ/ε roles | "ERM excess risk; C1/C2 unspecified; δ is confidence, ε is tolerance" |
| **S-GB4 edition and errata** | Edition read; page; translator note if the formula or a constant was corrected | "Chinese translation PDF p.60 (printed 59); no translator note at this page" |

A minimal record can carry all four in one ledger row. The useful discipline
is that **S-GB2 cannot be omitted when a bound is quoted as a warrant**, and
**S-GB4 cannot be omitted when the source is a translated edition with
corrections**.

## Reading rules

- Do not write "the theorem proves n samples are enough" without naming the
  class and the assumptions (S-GB1, S-GB2). The book's bounds are worst-case
  over a class, not a recommendation for a particular dataset.
- Do not turn a bound into a point estimate. `L_D(h) <= L_S(h) + epsilon` is
  an upper bound at confidence `1 - delta`; it does not predict `L_D(h)`.
- Do not quote a constant that the theorem leaves unspecified. If a bound is
  given as `O(...)`, say `O(...)`, not `2.4 * ...`.
- When a translator note changes a formula, mark it `[trans. note]` and keep
  the printed source text separate from the correction (K1085).
- Do not treat a bound that assumes i.i.d. as directly applicable to paired,
  grouped, or time-ordered data; either verify the sampling model or say the
  bound is only a heuristic reference (K1017, K1019).

## Worked example of a misleading quote

Suppose a note says: "By the VC theorem, 46 samples suffice for any classifier
with VC dimension 1." The provenance-safe version is:

> The book's Theorem 6.8 gives an upper bound of the form
> `C2 (d + log(1/delta))/epsilon^2` for a fixed hypothesis class under i.i.d.
> sampling and 0-1 loss; the constant C2 is unspecified. With d = 1,
> epsilon = 0.1, delta = 0.05 this is an asymptotic expression, not a claim
> that 46 samples suffice for a particular detector or a data-dependent
> selection procedure.

That is longer, but it does not silently promote a worst-case bound to a
dataset-specific guarantee.

## Limit

This note adds no automated check and no estimate of how many errata the
edition contains. It only fixes the vocabulary so that a later record can say
which of the three things (bound, assumption, edition) it is describing.
