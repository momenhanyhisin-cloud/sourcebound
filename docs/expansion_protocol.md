# Experiment-expansion protocol (design draft) — closing the "small sample" gap

**Jin Xi** · design proposal [P]; all numeric targets below are [D] derived from released
numbers by normal-approximation formulas (conservative: pairing ignored where it would
narrow intervals). Nothing here is a new experimental result.

Purpose: the external critique "samples are small" is correct. This protocol turns it into
concrete, pre-registerable sample-size and coding targets, so the next version of each paper
can tighten its claims instead of restating wide intervals.

## 1 Precision targets (derived) [D]

For a paired proportion difference with point estimate p = 0.40 (bias-lens register gap),
normal-approx 95% half-width = 1.96·sqrt(p(1−p)/n):
- n = 10 (current): ±0.304 — matches the reported wide bootstrap CI [−0.80, 0.00].
- n = 30: ±0.175.
- n = 41: ±0.15.
- n = 93: ±0.10.
Target: **n ≥ 30 topics minimum** (±0.18); **n ≈ 93** if a ±0.10 claim is wanted. Pre-register
the target half-width before collecting, not after.

deixis-probe: current 60 tokens give 0.47 vs 0.44 (p = 1.00) — underpowered. To detect a
0.15 difference (0.47 vs 0.32) with 80% power at α = 0.05 (two-proportion normal approx):
**≈163 tokens per group**. Pre-register that as the replication target; do not reinterpret
the current null as evidence of absence.

evidex: human annotation of **n = 300 stratified claim–evidence pairs** gives worst-case 95%
half-width ±0.057 for a proportion; stratify by bm25_norm band and by shared-term presence so
the rare high-coverage case (1/1132) is not missed by convenience sampling.

## 2 bias-lens expansion [P]

1. Topics: ≥30 (target 93), balanced across domains; keep the current 10 as a labelled
   pilot subset, never merge pilot and expansion silently.
2. Human corpora: ≥3 independent human sources (not one textbook), each ≥40 paragraphs,
   licence-checked; report per-source results, not only pooled.
3. Corpus-swap control: re-run the detector with the reference register swapped (train on
   casual, test on formal) to test whether the gap is reference-relative rather than
   authorship-related. Pre-register the predicted direction.
4. Uncertainty: paired bootstrap at item level, 2000 resamples, report per-register and gap
   CIs; report S = 1 − max flip with CI (theory note).
5. Negative-complete: report topics where the gap reverses or vanishes.

## 3 evidex annotation + agreement [P]

1. Two independent human coders label the 300 pairs (SUPPORT / CONTRADICT / NEI), blind to
   bm25_norm; a third adjudicates disagreements.
2. Report Cohen's kappa with bootstrap CI; if kappa CI includes low agreement, the lexical
   signature's construct is not validated — report that, do not tune to hide it.
3. Only after kappa is acceptable compute flip-rate / S for the paraphrase transformation;
   until then S remains "not licensable" (as the negative-result draft already states).
4. Release coding instructions + per-item judgements so any reader can re-judge (same
   disclosure standard as deixis-probe).

## 4 Collaboration / team evidence (answers "no team evidence") [P]

Cannot be fabricated; must be earned. Plan: recruit the two independent coders (paid or
course-credit, documented), name them in a contribution statement (CRediT-style), and seek a
workshop co-author for the expansion paper. Until then, every artifact discloses single-author
/ single-AI-assisted-coder status (deixis-probe already does). This protocol is the route from
"single-author audits" to genuinely team-validated results.

## 5 Gate

No tightened claim ships until: pre-registered n reached, kappa CI acceptable (evidex),
corpus-swap control run (bias-lens), and all negatives reported. Wide-CI pilot results stay
labelled as pilot.
