# Basis, isomorphism, and translation-errata provenance

Source: Ramji Lal, *Algebra 4: Lie Algebras, Chevalley Groups, and their
Representations* (Chinese translation, 2026-12-27), ch. 2, 4 and 5. PDF page
numbers; knowledge units K956, K972, K975, K982 (supporting: K955, K978).

Status: design note only. It adds no rule pack to `sourcebound numeric` and
changes no test or existing provenance claim.

## Why this note belongs in sourcebound

A provenance record normally answers: where did this value come from, and what
does it mean? Representation theory adds three traps that are easy to miss in
text-level provenance:

1. **Same object, different basis.** A finite-dimensional semisimple Lie
   algebra is determined up to isomorphism by its root system (the isomorphism
   theorem, K956). Inside that isomorphism class, a **Chevalley basis** is not
   unique: choosing a root order or changing signs changes the table of
   structure constants. The integers are a property of the basis, not a
   canonical fingerprint of the object (K972).
2. **Same group, different lattice or field.** The Chevalley group G(V,K) is
   built from an admissible lattice V_Z and a base field K. Changing the
   lattice conjugates the group, not the isomorphism class; changing the field
   changes the finite group and its order (K975). "The Chevalley group" without
   a field or representation is under-specified.
3. **Translated text is not the original text.** This Chinese edition carries
   many translator notes correcting the source, e.g. p.41 (the choice of n in
   the proof of Lie's theorem), p.49 (a wrong Killing-form matrix for sl(2)),
   p.118 (Serre's "3l-dimensional" claimed versus Dim L = l + |Phi|), p.213 (a
   duplicated (q^12 - 1) factor in |E7(q)|), and p.220 (exercise numbered
   8.3.9) (K982). A quotation that silently folds these corrections into the
   author's text misstates the source.

None of this is about machine learning as such. It is a clean, verifiable
example of the general provenance problem: **a mathematical object, its
coordinate presentation, and a corrected edition are three different things.**

## Proposed record fields (S-BI1–S-BI4)

These are proposed metadata fields for a sourcebound-style record when the
claim involves an algebraic object or a translated edition. They are not
implemented in a rule pack.

| Field | What it records | Example |
|---|---|---|
| **S-BI1 object + isomorphism certificate** | The isomorphism class and an explicit certificate: root system or Dynkin type, rank, and the map or basis used | "type A2, rank 2; identification in a stated Chevalley basis" |
| **S-BI2 basis, order and gauge** | Basis choice, root order, sign conventions, and any normalisation (e.g. sign of structure constants) | "Chevalley basis with simple roots ordered (alpha1, alpha2); signs as in source p. ..." |
| **S-BI3 lattice, field and construction** | For Chevalley groups: the L-module V, admissible lattice, base field K and its characteristic | "G(V,K) with V the natural 3-dimensional module, K = F_q, q odd" |
| **S-BI4 edition and errata status** | Which edition was read; whether a statement is original text, translator's correction, or independently re-derived; page checked | "Chinese translation p.118; translator note says '3l' is inconsistent with Dim L = l + |Phi|" |

A minimal record can carry all four in one ledger row. The useful discipline is
that **S-BI2 cannot be omitted when a number is copied from a basis-dependent
table**, and **S-BI4 cannot be omitted when the source is a translation with
corrections**.

## Reading rules

- Do not compare two structure-constant tables entry by entry and infer
  isomorphism or non-isomorphism. First check whether an explicit isomorphism
  (or a change-of-basis map) is supplied (K956, K972).
- Do not treat a sign change in a Chevalley constant as a different algebra.
  The constant nu_{alpha,beta} is plus or minus (r + 1), depending on the
  chosen signs of the root vectors (K972).
- Do not write "the Chevalley group is simple" without the exceptions: the
  adjoint group is simple except A1(q) for q = 2, 3, B2(2) and G2(2) (K980).
- When quoting a translation, mark a translator's correction as `[trans. note]`,
  not as the author's sentence. Check the original edition when the correction
  changes the claim itself (K982).

## Worked example of a misleading quote

Suppose a note says: "Serre's construction uses 3l generators because the
source gives a 3l-dimensional Lie algebra." That is exactly the point where
the translator flags a conflict: Dim L = l + |Phi| is not 3l in general
(K982, PDF p.118). The provenance-safe version is:

> The source's theorem statement (as printed, p.118) says "3l-dimensional";
> the translator notes that this conflicts with Dim L = l + |Phi|. Treat the
> dimension claim as unverified until checked against the original edition.

That is longer, but it does not silently promote an erratum to a theorem.

## Limit

This note adds no automated check and no estimate of how many errata the
edition contains. It only fixes the vocabulary so that a later record can say
which of the three things (object, basis, edition) it is describing.
