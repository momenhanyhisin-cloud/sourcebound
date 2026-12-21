# Debiasing ledger and validation-sample provenance

**Status:** design note and draft record shape. It adds no rule, no schema
change, and no new number. The illustrative numbers are the paper's reported
simulation values, not results from this repository.

## Why this note exists

When an LLM output enters a regression, a naive estimate can be reported with a
standard error, a p-value, and a confidence interval — all computed correctly —
and still be biased because the model error is correlated with the regressors.
Ludwig, Mullainathan, and Rambachan (2026) propose a small validation sample to
estimate the bias term and subtract it:

```
β_naive = β* + λ_{ε|W}
β_debiased = β_naive - λ̂_{ε|W}
```

The second estimate depends on choices that are invisible in the final table:
where the validation sample came from, whether it was split at the document or
sentence level, which LLM version and prompt were used, how `λ̂` was computed,
how many bootstrap draws were run, and what coverage was obtained. Those choices
are provenance facts. `sourcebound` already records where a sentence comes from;
this note proposes recording where a **debiased estimate** comes from.

## 1. What the ledger must carry

A debiasing record should answer five questions:

1. **What was estimated?** The target parameter, the role of the LLM output
   (dependent variable, regressor, label, or proxy), and the specification.
2. **Where did the validation labels come from?** Sampling frame, sample size,
   selection rule, whether the validation sample is disjoint from the evaluation
   sample, and whether the split groups by document or unit.
3. **Which model and prompt produced the error?** LLM name, version, training
   cutoff if known, prompt text, and any date instruction. A prompt is part of
   the measurement instrument.
4. **How was the correction computed?** The regression used for `λ̂`, the
   bootstrap scheme and number of draws, and whether the interval is percentile,
   basic, or studentized.
5. **What remains unverified?** If no validation sample exists, or if the
   sample is not representative, or if the LLM version changed between runs,
   record that as a limitation rather than omitting the field.

## 2. Draft record shape

This is a proposal only; it does not change the existing ledger JSON schema.

```json
{
  "record_type": "debiasing",
  "estimate_id": "EXAMPLE-001",
  "target": "estimation",
  "role_of_llm_output": "dependent_variable",
  "specification": "Y_hat_llm ~ W",
  "llm": {
    "name": "PAPER_EXAMPLE",
    "version": "PAPER_EXAMPLE",
    "training_cutoff": "unknown",
    "prompt": "PAPER_EXAMPLE",
    "date_instruction": "none"
  },
  "validation_sample": {
    "n": null,
    "sampling_rule": "PAPER_EXAMPLE",
    "source": "PAPER_EXAMPLE",
    "disjoint_from_evaluation": true,
    "grouped_split": "document"
  },
  "correction": {
    "naive_estimate": null,
    "lambda_hat": null,
    "debiased_estimate": null,
    "bootstrap_draws": null,
    "interval_type": "PAPER_EXAMPLE",
    "reported_coverage": null
  },
  "limitations": [
    "validation sample representativeness not verified",
    "LLM version not pinned"
  ],
  "status": "draft"
}
```

`null` is deliberate: an unknown number must not be filled with a plausible
value. In a real record, `PAPER_EXAMPLE` strings would be replaced by actual
names or deleted.

## 3. Mapping to the paper's reported example

The paper's simulation uses a 5% validation sample (about 250 bills) or a
5,000-case random sample, 1,000 repetitions. After debiasing, reported
normalized bias central intervals are about ±0.05–0.06 and coverage 0.90–0.946;
the uncorrected plug-in estimator can have bias from −2.1 to 2.2 and coverage as
low as 0.38. A ledger entry for that simulation would put these numbers in
`correction` and mark `status: "paper_example_not_ours"`.

The ledger should also record what the simulation does **not** establish: the
result is for the paper's data-generating process, not a guarantee for a new
corpus or a new LLM version.

## 4. Audit questions

- Is the validation sample disjoint from the test/evaluation sample? If not, the
  reported coverage is optimistic.
- Is the split by document or by sentence? Sentence-level splits can leak the
  same document across train and validation.
- Is the LLM version pinned? A change in version changes the measurement error,
  so `λ̂` from one version cannot be assumed to apply to another.
- Is a date instruction recorded as a prompt setting, not as a leakage fix? If
  the provenance record says "leakage controlled by prompt", flag it.
- Does the table report both `β_naive` and `β_debiased`, with the validation
  sample size and bootstrap coverage? Reporting only the debiased point estimate
  hides the correction's uncertainty.

## 5. Scope and limits

This note is a record design, not an implementation. It does not add a rule to
`sourcebound`, does not alter the ledger schema, and does not verify any
estimate. It covers the linear-regression debiasing in Ludwig et al. (2026);
non-linear models, instrumental variables, and panel designs are open gaps.

## Reference

Ludwig, Jens, Sendhil Mullainathan, and Ashesh Rambachan. “Large Language
Models: An Applied Econometric Framework.” *Annual Review of Economics* 18
(2026): 283–316. https://doi.org/10.1146/annurev-economics-120925-105620.

Knowledge anchors: K463–K474 (prediction vs estimation, no-training-leakage,
validation-sample debiasing, coverage).