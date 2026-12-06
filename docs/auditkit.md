# auditkit — the Evaluation Forensics tool family (umbrella)

**Jin Xi** · umbrella document for eight public repositories · status: living document

> Label key: [F] = fact from a released repository or cited paper; [P] = proposal original to
> this document. Every number below is copied from the released repos, not recomputed or
> rounded into a new claim. Drafts are labelled as drafts; nothing here is a publication.

## 1 What auditkit is [P]

auditkit is the name for a family of small, dependency-light tools that treat an evaluation
result as an *artifact to be audited*, not a number to be trusted. The family is organised by
the four-layer Evaluation Forensics framework (position draft, `sourcebound/paper/
position_draft.md`): construct validity, evidence chain, provenance, reproducibility. Two
further repos are study/opportunity infrastructure and are deliberately outside the audit
core, so the family never overclaims its scope.

## 2 Layer → tool → released evidence [F]

| Layer | Tool | Repo | Tests | Key released finding | Paper artifact |
|---|---|---|---|---|---|
| Construct validity | bias-lens | bias-lens | 40 | register flip: flag 0.50 formal → 0.90 casual, gap −0.40, bootstrap CI [−0.80, 0.00] | `paper/workshop_draft.md` (draft) |
| Construct validity (probe) | deixis-probe | deixis-probe | 16 | CS activation hypothesis NOT supported: 0.47 vs 0.44, Fisher p=1.00; single AI-assisted coder disclosed | `paper/labels_are_not_meanings.md` (theory note) |
| Evidence chain | evidex | evidex | 206 | synthetic LODO 0.9959 vs real best-candidate 0.860 (rank 1) vs 1.000; 1/1132 pairs ≥80% coverage; 322/332 no shared term | `paper/negative_result_draft.md` (draft) |
| Evidence chain (intra-text) | veritext | veritext | 13 | C1–C5 consistency diagnostics (numeric conflict, dangling reference, empty causality, unsupported universal, bare number); pure stdlib | README (no aggregate score claimed) |
| Provenance / drift gate | sourcebound | sourcebound | 93 | 23 rule ids / 21 machine-checked; 66/77 claims trace only to baseline, surfaced as standing warning | `paper.md` (JOSS draft) |
| Reproducibility | CI + SHA-256 | all five Python repos | 368 total | every push runs tests + fixture checksums; badges green | repo CI configs |

Outside the audit core (infrastructure, not evaluation tools): school-radar, nihongo-prep-hub,
opportunity-radar. Counting them in the "eight public repositories" claim is correct; counting
them as audit tools would not be.

## 3 The cross-cutting criterion [P]

The construct-stability audit (`deixis-probe/paper/labels_are_not_meanings.md`) is the
criterion that ties the layers together: hold the construct constant, vary meaning-preserving
context, report label flip-rate S with a paired bootstrap CI and a pre-registered threshold.
bias-lens supplies a register instance (S = 0.60, CI ≈ [0.20, 1.00], derived from the reported
gap CI); evidex supplies a paraphrase instance where S is not yet licensable without human
labels. veritext and sourcebound supply the intra-text and provenance hygiene that make any
such audit reproducible.

## 4 How to cite / reuse [P]

Cite the umbrella (this file) plus the specific repo and artifact you use. Drafts must be
cited as manuscripts in preparation, never as published papers. Each repo pins its fixtures by
SHA-256 and runs CI on push, so a cited number can be regenerated from the cited commit.

## 5 Roadmap (proposals, not built) [P]

1. An evaluation-audit leaderboard whose ranking key is audit-completeness and stability S,
   not raw score (protocol draft: `docs/audit_leaderboard_spec.md`).
2. Wider transformation families T (paraphrase, round-trip translation) with human validation
   of "meaning-preserving", and larger samples (n ≥ 30 topics for bias-lens; multiple human
   corpora) before any stability claim is tightened.
3. Unified CLI facade: implemented as `python -m sourcebound.auditkit` (13 facade tests,
   included in the 93); kept inside sourcebound so the public-repo count stays eight.
