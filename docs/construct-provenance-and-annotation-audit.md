# Construct provenance and annotation audit

**Status:** design note and proposed ledger fields. It adds no rule, no schema
change, and no new result. `sourcebound` currently checks whether a claim is
locatable and permitted; it does not yet check where a *measurement* came from.

## Why this note exists

The existing provenance chain in `sourcebound` is:

```
source material -> claim -> approved baseline -> deliverable sentence
```

Many empirical claims add a second chain:

```
construct -> dimensions -> codebook -> annotators -> classifier -> aggregate index -> downstream model
```

If that second chain is missing, a result can look reproducible while the
construct is not. Two examples from the 2026 literature make the gap concrete:

- **AAI (Investor distraction).** A five-dimension narrative index
  (`Tone + Optimism + Specificity + Directness − |Aggressiveness|`) built from
  283 annotators, 12,192 sentences, a Naive Bayes classifier, and equal weights.
  The paper reports in-sample accuracy 79.0–84.4% and 10-fold cross-validated
  accuracy 56.3–84.5%; it does not report an inter-coder agreement coefficient
  on the pages reviewed.
- **PEF (Purchase-evoking frequency).** A post-level purchase-intent model
  (QCC-DML, 3,524 labeled Instagram posts, five Prolific annotations per post)
  aggregated into a product-feature count and then regressed on sales.

In both cases the downstream number is only as good as the chain above it. A
ledger that records only the final coefficient cannot tell a reader which step
was weak.

## 1. The chain to record

1. **Construct definition.** The concept the measure is supposed to represent,
   stated before the model is chosen. "Narrative richness" is not "tone"; a
   construct note should say what is included and what is excluded.
2. **Dimensions and sign.** Each dimension, its scale (for example −2 to +2),
   and its sign in the aggregate. `|Aggressiveness|` enters with a minus sign;
   that is a theoretical choice, not a coding accident.
3. **Codebook.** The label definitions, examples, and boundary cases. If the
   codebook is not public, say so.
4. **Annotation sample.** Number of annotators, number of units, sampling frame,
   who annotated, training, and whether each unit received multiple independent
   labels. For QCC, five annotators per post; for AAI, 283 annotators over
   12,192 sentences.
5. **Classifier or aggregation.** The model or formula that turns labels into a
   score; validation protocol (in-sample vs cross-validated, folds grouped by
   document or firm); and any dimensionality reduction (PCA share, equal
   weights).
6. **Downstream use.** How the score enters a regression or index: level,
   change, lag, interaction, or a count. An aggregate that is a count (PEF)
   has a different error structure from a mean score (AAI).

## 2. Proposed ledger fields (S-CP)

These are drafts, not implemented schema. They extend the existing claim ledger
without changing its current fields.

- **S-CP1 — `construct_id` and `construct_definition`.** A stable identifier and
  a one-sentence definition. The sentence must be written before any model
  result is recorded.
- **S-CP2 — `dimensions`.** A list of `{name, scale, sign, definition}`. The
  aggregate formula (for example, `Tone + Optimism + Specificity + Directness −
  |Aggressiveness|`) is stored as text and versioned.
- **S-CP3 — `coding`.** `{n_annotators, n_units, sampling_frame, labels_per_unit,
  agreement_statistic, agreement_value, agreement_status}`. If no agreement
  statistic exists, use `agreement_status: "not_reported"`; do not leave the
  field blank.
- **S-CP4 — `classifier`.** `{model, train_size, validation_protocol,
  in_sample_metric, cross_validated_metric, folds_grouped_by}`. Report the
  validation protocol, not only the best number.
- **S-CP5 — `aggregation`.** `{unit_of_analysis, aggregation_rule, weights,
  dimensionality_check}`. For equal weights, record the reason and the
  first-component variance share if it was computed.
- **S-CP6 — `downstream_use`.** `{role (outcome | regressor | label | count),
  lag, interaction, model_specification}`. An aggregate used as an interaction
  term has a different interpretation from one used as a level.

## 3. Audit questions

- Does the construct definition mention only what the codebook can code? If the
  definition says "narrative complexity" but the codebook codes tone, optimism,
  specificity, directness, and aggressiveness, the mismatch is a finding.
- Are all dimensions reported, including weak ones? A single favorable
  attribute should not stand in for a five-dimension index.
- Is classification accuracy presented as if it were inter-coder agreement? If
  agreement was not measured, say "not reported" rather than converting an
  accuracy number.
- Does the aggregation drop variance? If a PCA or single factor is used, what is
  the share explained? If equal weights are used, is that stated as a choice?
- Does the downstream model use a lag or an interaction? An interaction term
  `AAI × D` answers a different question from a main effect `AAI`.

## 4. How this maps onto sourcebound

`sourcebound` already stores, for each claim, a file, a character span, a line,
and a status (`verified` / `placeholder` / `inferred`). The construct ledger is
a parallel object: one record per construct, linked to the claims that use it.
A linter rule could later check that any claim mentioning a named construct has
a construct record; that rule is **not implemented** here and would need a
decision about where construct records live (a sidecar JSON file is the least
invasive option).

The existing `docs/agent-tool-trace.md` proposal is a sibling: it records where
an action came from; this note records where a measure came from. Neither is a
rule pack yet.

## 5. Scope and limits

This note uses two 2026 papers as examples; it does not claim they are
representative of all text measures. It does not add an agreement statistic,
does not recompute any paper's numbers, and does not change `sourcebound`'s
exit codes. The papers' own limits — U.S. firms, one platform, observational
sales regression, small samples — travel with their examples.

## References

Gietzmann, Miles, Francesco Grossetti, and Craig M. Lewis. “Investor Distraction
and Multi-Dimensional Financial Narrative.” *Review of Accounting Studies* 31
(2026): 334–373.

Yang, Zhechao, Qili Wang, Liangfei Qiu, and Hsing Kenneth Cheng. “Identifying
Purchase-Evoking Social Media Posts: A Theory-Driven Deep Multimodal Learning
Framework.” *Production and Operations Management* (2026).