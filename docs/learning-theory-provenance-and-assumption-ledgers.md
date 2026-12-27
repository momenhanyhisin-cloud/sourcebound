# Learning-theory provenance and assumption ledgers

Source: Mehryar Mohri, Afshin Rostamizadeh and Ameet Talwalkar,
*Foundations of Machine Learning* (2nd ed., Chinese translation), ch. 2–5,
14; Philipp Petersen and Jakob Zech, *Mathematical Theory of Deep Learning*
(Chinese translation), ch. 14–15. PDF pages; knowledge units K1091, K1093,
K1097, K1107, K1160, K1225, K1228–K1232. Supporting: K1099, K1100, K1101.

Status: design note only. It changes no rule, schema, or test.

## Why a bound needs more than a number

A statement such as “the generalization error is at most 0.18” is incomplete
until four things travel with it: the theorem, its assumptions, the direction
of the inequality, and the model-selection history. Maxwell-style provenance
for an empirical number (P-N1–P-N6) is not enough for a theorem-derived
number; the theorem itself has a domain of validity (K1091, K1225).

Examples of silent changes that break a bound:

- swapping “there exists a network of size N” (K1183, K1199) for “SGD on this
  dataset reaches error ε in N steps”;
- using a bound that assumes a fixed hypothesis class after selecting the
  architecture, threshold or prompt on the same data (K1101);
- quoting a high-probability bound as a confidence interval, or dropping the
  dependence on δ, ε, dimension d, smoothness k, or weight bound B;
- citing a Rademacher bound (K1093) and a VC bound (K1097) as if their
  constants were interchangeable; they use different complexity measures and
  loss conventions.

## Proposed ledger fields (S-LT1–S-LT4)

| Field | Question | Example answer |
|---|---|---|
| **S-LT1 theorem identity** | Which theorem/lemma, in which book and edition, PDF page? Is the Chinese wording original or a translator note? | “Mohri, ch. 3, PDF p.43, VC bound; no translator note on this page” |
| **S-LT2 assumptions** | List every premise used: bounded loss, i.i.d./exchangeable sampling, fixed class, convexity, smoothness, strong convexity, weight bound, overparameterization. | “loss ∈[0,1]; S iid; H fixed before S; d finite” |
| **S-LT3 direction, constants and variables** | Is it an upper bound, lower bound, equivalence, or asymptotic? Which quantities are constants, which grow with m/d/ε? | “upper bound; O(√(d/m)); constants omitted; not a lower bound” |
| **S-LT4 selection and version** | What was chosen after seeing the same sample (architecture, kernel, λ, threshold, prompt)? Which release/errata set? | “λ chosen by 5-fold CV on same 30 topics; bound not valid as a post-selection guarantee” |

## Worked examples

- “VC dimension is d, so m = 100 is enough” is not a theorem. The bound also
  needs ε, δ, loss range, and whether d ≤ m; and it gives an upper bound, not
  a sample-size necessity (K1097).
- “Double descent says more parameters help” is a misreading. The bound is a
  minimum of a capacity term and a norm/regularity term (K1232), and the
  interpolation peak has large weight norm (K1231). Report the regime and the
  selection rule (K1230, K1233).
- “The stability bound says leave-one-out is safe” is not automatic. Uniform
  stability requires replacing one training point and bounding the loss change
  at every test point (K1160). Reusing the fitted model and perturbing one
  input token is a different operation.
- “Our train error is zero, so the approximation theorem applies” confuses
  approximation with interpolation. Interpolation only says the training
  points are fit; it does not say the function between points is close to the
  target (K1206).

## Minimal reading checklist

1. What kind of claim is this: approximation, optimization, generalization,
   or robustness? They are separate (K1178).
2. Is the bound upper or lower; what are ε, δ, m, d, and the constants?
3. Which premises could fail on this dataset: iid, bounded loss, fixed class,
   convexity, lazy regime, controlled Lipschitz constant?
4. Which choices were made after seeing the evaluation data (S-LT4)?

Do not put a theorem-derived number into `numeric` as if it were a measured
value; if it must be recorded, mark its theorem, page and assumptions in the
note field. No rule or test changes because of this note.