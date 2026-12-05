# Fidelity lint report

**Result: PASS** — 0 error(s), 2 warning(s), 21 rule(s) executed.

| Rule | Severity | Where | Message | Excerpt |
|---|---|---|---|---|
| R01w | warn | fixtures/ailem2027/a0_reading.txt | 66 of 77 verified claim(s) were located in the baseline only, not in the constraint source (e.g. clm_0001, clm_0002, clm_0003, clm_0005, clm_0006) [severity set to warn by the rule pack] |  |
| R12 | warn | fixtures/ailem2027/16x9_reading.txt | measured colour #4A4A4A carries 29.2% of the text but is outside the declared palette [severity set to warn by the rule pack] |  |

## Not machine-checked

- **R16** — deliver a 3-line outline first, then the full output without stopping for confirmation
- **R17** — end with a self-check block of at most 8 lines