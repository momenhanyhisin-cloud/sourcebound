# Evaluation Forensics: Treating NLP Evaluation as Evidence, Not Scores

**Jin Xi** · Zhengzhou University · position paper draft (arXiv / evaluation workshop)

## Abstract

NLP evaluation reports scores; forensics reports evidence. We argue that an evaluation
conclusion is only trustworthy when it can be traced to the data that licenses it, audited by
the people it affects, and accompanied by its negative results. We name this stance
**Evaluation Forensics** and organise it into four layers — validity, evidence chain,
provenance, reproducibility — each instantiated by a small open tool and a reported failure.
The position is deliberately not a better model: it is a different reporting contract for
evaluation itself. We state three principles, answer the three objections most likely to be
raised (small samples, hand-implemented statistics, no state-of-the-art), and sketch a
doctoral agenda that pairs linguistic validity with statistical inference and engineering
reproducibility.

## 1 The problem: scores without evidence

Benchmark saturation and contamination mean a high score no longer guarantees the ability it
names [@bowman2021]. When evaluation outputs are used to sanction people — grading, hiring,
retraction — the missing ingredient is not accuracy but *evidence*: which data licenses this
verdict, and could the affected person check it? Detector bias against non-native writers
shows the cost of score-only reporting: a verdict that reflects register, not authorship,
still reads as an authoritative number [@liang2023]. Claim verification shows the same gap at
the sentence level: relevance is not support, and a single similarity score hides the
difference [@thorne2018].

## 2 Four layers, four instruments

**Layer 1 — Validity.** Does the instrument measure the construct it names? A counterfactual
register audit (bias-lens) holds the source constant and varies register: a perplexity
detector with AUC 0.93 flags 50% of formal but 90% of casual text from the same model, i.e. it
measures distance from its training corpus, not authorship. The paired gap's bootstrap
interval touches zero at n=10; we report it as a pilot signal, not an established effect.

**Layer 2 — Evidence chain.** Can each label be pointed at in the source? A claim–evidence
tracer (evidex) separates SUPPORT / CONTRADICT / INSUFFICIENT / IRRELEVANT and returns
character-offset evidence spans. Its lexical features reach macro-F1 0.9959 on a synthetic
set but do not transfer to real abstracts (best-candidate normalised BM25 0.860 vs 1.000);
we publish that negative transfer result and gate real-task accuracy behind human agreement.

**Layer 3 — Provenance.** Can each sentence of a deliverable be traced to an approved source,
and does it violate a project prohibition? A drift gate (sourcebound) binds sentences to
source spans and executes written prohibitions as a data-defined rule pack; on the author's
own conference poster it surfaces, rather than hides, that 66 of 77 claims trace only to the
baseline. Provenance here follows the spirit of W3C PROV [@moreau2013] at the deliverable
boundary.

**Layer 4 — Reproducibility.** Does a fresh machine regenerate the same numbers? All four
instruments ship their data, pin it by SHA-256, and re-run their tests (368 across the five
Python projects) on every push via continuous integration, following reproducibility
principles that treat data, code and workflow as citable artifacts [@stodden2016].

## 3 Three principles

1. **Traceable.** Every evaluation conclusion carries a pointer to the evidence that licenses
   it (sentence span, source file, fold), not merely a score.
2. **Auditable.** Every evaluation tool exposes its features, thresholds and failure modes so
   the affected person can inspect and contest the verdict.
3. **Negative-complete.** Every negative result, null interval and non-transfer is reported
   with the same prominence as a positive one; a ceiling from construction is labelled as
   plumbing, never as task competence.

## 4 Why a third space

Engineering reviewers ask for scale; linguistics reviewers ask for theory; NLP reviewers ask
for state-of-the-art. Evaluation Forensics does not compete on any single axis. It occupies
the intersection that all three implicitly rely on but rarely staff: linguistic validity
(what does the instrument measure), statistical inference (how strong is the evidence), and
engineering reproducibility (can anyone regenerate it). The combination is scarce precisely
because each community outsources the other two.

## 5 Objections and responses

**"Samples are too small."** Correct, and stated: the register audit is a pilot (n=10 topics)
whose interval touches zero. The contribution is the *design* that isolates style from source
and the honest interval, plus a concrete plan to scale (≥30 topics, multiple human corpora).
A pilot that names its power is more useful than an overclaimed effect.

**"Why implement statistics by hand?"** Because auditability requires knowing each estimator's
assumptions and boundaries. Hand-implemented Fisher/bootstrap/calibration are validated
against published values and hand-computable tests; the goal is not to replace scipy but to
make the tool's own arithmetic inspectable.

**"No state-of-the-art."** The object of study is evaluation, not a leaderboard entry. A
negative transfer result and a reproducible failure analysis are contributions to evaluation
science even when no model improves.

## 6 A doctoral agenda

RQ1: Which constructs do deployed language evaluators actually measure, and how can
counterfactual designs bound the gap between construct and score? RQ2: What evidence
representation (spans, provenance graphs, calibration) lets affected users audit a verdict
without trusting the vendor? RQ3: How should negative and non-transfer results be published
and aggregated so the field accumulates evidence about failure, not only success?

## 7 Conclusion

Evaluation Forensics reframes evaluation from scoring to evidence-bearing. It asks that every
verdict be traceable, every tool auditable, and every negative result reported. The four
instruments and their failures are offered as existence proofs that this contract is
buildable by a small team, on a laptop, with public data and public tests.

## References
