# Claim migration: provenance across versions of a text

sourcebound currently binds a claim to a source span inside one approved baseline. Real deliverables also move claims between versions: an abstract, a full text, a poster, a translation, or a model-generated summary. This note specifies a provenance extension for that movement. It is a design note, not an implemented rule pack.

## Why

Isch et al. (2026) compared claims in abstracts with matched claims in full texts. Among 100 cross-sectional articles, 44% of articles whose abstracts were purely descriptive had at least one unhedged causal sentence in the full text; the same was true for 72% of articles with conditional or implied abstracts and 100% of articles with direct causal abstracts. In the LLM summary experiment, 99.3% of summaries based on original abstracts contained causal claims, against 30.3% under an AI-feedback condition, and a careful prompt reduced causal language but did not remove it.

A ledger that records only "this sentence appears in the baseline" cannot see a hedge disappear or an association become a causal verb between versions. The extension gives each derived claim a parent and records the transformation.

## Proposed ledger fields

| Field | Meaning |
|---|---|
| `claim_id` | stable identifier for the claim in the derived text |
| `parent_claim_id` | the claim in the parent version, or null for a new claim |
| `source_version` | `abstract`, `full_text`, `summary`, `translation`, `poster`, etc. |
| `span_start`, `span_end` | character offsets in the source version |
| `claim_type` | `descriptive`, `associational`, `conditional_causal`, `direct_causal` |
| `hedge_tokens` | hedge markers present in the span |
| `design_label` | the study design the claim is about, when stated |
| `transformation` | `verbatim`, `paraphrase`, `summary`, `translation`, `synthesis` |
| `permitted` | boolean; false when a prohibition rule forbids the sentence |

## Proposed migration checks

- **M1 unbound derived claim.** A derived claim with no `parent_claim_id` and no source span fails, matching the existing R01 logic.
- **M2 hedge loss.** A parent claim carries a hedge token and the child claim carries none, with no recorded justification: warning, or error when `transformation` is `verbatim` or `translation`.
- **M3 causal upgrade.** A parent claim is associational or conditional and the child claim is direct causal: error unless a reviewer note records a new evidence source.
- **M4 attribution shift.** A parent claim is about the current study and the child turns it into a general statement about the literature: warning.
- **M5 missing design label.** A direct causal claim in a derived text carries no `design_label`: warning. The claim may still be legitimate, but the reader cannot see its warrant.
- **M6 silent deletion.** A placeholder or required marker present in the parent is absent from the child: reuse the existing placeholder-contract error.

## Example record

```json
{
  "claim_id": "d014",
  "parent_claim_id": "a007",
  "source_version": "summary",
  "span_start": 120,
  "span_end": 168,
  "claim_type": "direct_causal",
  "hedge_tokens": [],
  "design_label": "cross_sectional",
  "transformation": "summary",
  "permitted": true
}
```

With a parent of `associational` and a parent span containing `may`, this record triggers M2 and M3, and M5 if the design label is omitted.

## Boundary

This extension checks whether a derived sentence is traceable and whether its strength changed. It does not decide whether the underlying claim is true, and it is not a substitute for reading the source. The field set is deliberately small so a linter can run without a model.

## Sources

- Isch, C., Dörr, T., Fasching, N., Jennings, G., & Watts, D. J. (2026). *Quantifying the prevalence and impact of overreaching causal claims in social science*. Nature Human Behaviour. DOI: 10.1038/s41562-026-02553-x. (P5)
- Choi, J., Li, D., & Macciocchi, D. (2026). *Human Capital Disclosure and Labor Market Outcomes: Evidence from Regulation S-K*. Journal of Accounting Research, 64(4), 1685–1725. DOI: 10.1111/1475-679x.70036. (P6)
