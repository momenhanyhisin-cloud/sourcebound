# Verification report — re-run on 2026-12-06 (substance check, not badge recital)

Method: shallow-cloned the five Python repos from GitHub main and ran `python -m unittest
discover -s tests` locally (sourcebound re-run from the working checkout after adding the
auditkit facade: 93 tests, of which 13 are facade tests); queried shields badges for all eight
repos; resolved citation keys against each .bib; grepped forbidden AILEM terms; recomputed
precision/power targets.

## 1 Tests actually executed (local re-run)
| repo | tests | result |
|---|---|---|
| veritext | 13 | OK |
| deixis-probe | 16 | OK |
| bias-lens | 40 | OK |
| evidex | 206 | OK |
| sourcebound | 93 | OK |
| **total** | **368** | all OK |

## 2 CI badges (all eight public repos)
veritext, deixis-probe, bias-lens, evidex, sourcebound, school-radar, nihongo-prep-hub,
opportunity-radar → all `build: passing`. Public-repo count = 8 (matches CV claim).

## 3 Citation keys
paper.md / workshop_draft.md / negative_result_draft.md / position_draft.md /
labels_are_not_meanings.md → every [@key] resolves in its .bib; missing = none.

## 4 Forbidden AILEM terms ("invited paper", "20-minute")
CV builder + all five paper drafts + SOP body + plans: 0 claim-hits. The single grep hit is
`sop/sop_draft.md` line 7, the instruction "Do not add 'invited paper'…" — a prohibition, not a
claim. AILEM wording remains: accepted poster + invited talk, Abstract ID 12, 13–14 May 2027.

## 5 Authorship
Software/paper author = Jin Xi (sourcebound LICENSE/pyproject/paper.md, commit d09b56f4).
AILEM fixtures + handover memo retain the frozen "Xin Jian" intentionally (real delivered
artwork; memo forbids rewriting). To change at camera-ready, update the real poster first.

## 6 Precision / power targets (derived, normal approx; see expansion_protocol.md)
bias-lens n=10 ±0.304; n=30 ±0.175; n=41 ±0.15; n=93 ±0.10.
deixis ≈163 tokens/group for 80% power to detect 0.15.
evidex n=300 annotated pairs → worst-case ±0.057.

## 7 What this report does NOT certify
It certifies reproducibility/consistency of released artifacts, NOT scientific validity of any
claim. Validity gates (sample size, kappa, corpus-swap) remain open per expansion_protocol.md.
