# Reproducibility and discretization: a numeric provenance checklist

This note records a provenance gap that is easy to miss in a ledger of claims:
a numerical value is not a bare fact. It is the output of a model, a domain,
a discretization, a solver and a post-processing rule. If the ledger stores
"the answer is 0.83" without those fields, two incompatible computations can
be filed as the same claim.

Sources read for this note (2026-12-22): Y. Shapira, *Linear Algebra and Group
Theory for Physicists and Engineers* (2nd ed., Chinese translation), K656–K685;
A. Jentzen et al., *Mathematical Introduction to Deep Learning*
(arXiv:2310.20360v3), K686–K722; jshn9515, *Deep Learning Notes*, K723–K765.

## 1. Four examples of a number that is under-specified

| Stored claim | Missing provenance | Source fact |
|---|---|---|
| "the finite-element solution converges" | mesh, element family, time step, linear solver tolerance | The Einstein-equation chapter assembles ten metric components with tetrahedral finite elements, implicit time stepping and Newton iteration — and the author states the algorithm is not yet implemented (K685, p. 447). |
| "the stationary distribution is unique and the chain converges" | irreducibility *and* aperiodicity | The book's irreducibility statement only gives a unique stationary distribution; the translator's note adds aperiodicity, gives a two-node periodic counter-chain, and notes that the printed inequality omits µ≠1 (K664–K665, p. 117). |
| "training reaches the optimum" | optimizer, learning rate schedule, initialization, loss | SGD with a constant step on a noisy quadratic has positive asymptotic error; step sizes must satisfy competing conditions (K705–K706). Gradient descent convergence shows only a critical point under KL assumptions, not a global minimum (K711). |
| "the model is in eval mode" | checkpoint buffers and framework version | BatchNorm inference uses stored running statistics, not the current batch; a checkpoint missing those buffers changes the function (K713–K714, K742). |

## 2. Two kinds of numeric claim

**Deterministic numerical claim** (a computed constant, a convergence order, a
residual). Provenance minimum: equation/algorithm, domain and boundary
conditions, discretization (basis, mesh, step), solver and tolerance,
arithmetic precision, and the post-processing formula.

**Statistical or learned claim** (accuracy, loss, flag rate, effect size).
Provenance minimum: dataset and split, loss, optimizer and schedule, random
seeds and number of restarts, train/eval mode, confidence interval or test,
and the exact model version.

The distinction matters because a deterministic claim can be verified by
re-running the solver; a learned claim can only be bounded in distribution and
needs repeated runs. Treating one as the other is a provenance error even when
the number is correct.

## 3. Proof assumptions are provenance too

The overall-error bound in Jentzen et al. (Proposition 14.2.1, p. 618) is stated
under restrictions such as parameters confined to a box and a conditional-mean
assumption on the target. The bound has the form

`L² error ≤ approximation + 2 × generalization gap + optimization error`.

If a downstream note quotes the inequality without the assumptions, the ledger
is storing a theorem whose premises are not in scope. The same applies to the
matrix book: the Jordan decomposition is algebraic over the stated field, and
the finite-element error statements require a regular mesh (K677, K683).

## 4. Proposed ledger fields (P-N1–P-N6)

These are the fields now enforced by the `sourcebound numeric` gate (section 6):

- **P-N1 Domain and unit** — what the number counts, in what unit, over what
  population or domain.
- **P-N2 Discretization** — basis/mesh/step or dataset/split; what was
  approximated by what.
- **P-N3 Solver and tolerance** — algorithm, stopping rule, numerical
  precision, or optimizer + learning-rate schedule.
- **P-N4 Mode and version** — library/model version, train/eval mode, stored
  buffers, checkpoint hash.
- **P-N5 Uncertainty** — interval, seed count, or test; for deterministic
  solvers, the residual or error estimate.
- **P-N6 Premises** — theorem assumptions or experimental scope, including
  what the author says is not implemented or not tested.

A claim without P-N1–P-N6 should be labelled *insufficiently specified*, not
*false*. That keeps the ledger honest in both directions: it does not accuse a
correct number of being wrong, and it does not let an unreproducible number
pass as established.

## 5. What this changes in this repository

The rule engine is unchanged; the gate is an opt-in subcommand. The note gives
reviewers a fixed list of questions for any numeric sentence that enters the ledger, and
it records two source-text defects worth remembering: the missing aperiodicity
condition (K664–K665) and the unimplemented numerical-relativity algorithm
(K685).

## 6. Implemented: `sourcebound numeric`

The P-N1–P-N6 proposal is now an executable gate in `src/sourcebound/numeric.py`
and the CLI subcommand `sourcebound numeric`:

```bash
PYTHONPATH=src python3 -m sourcebound numeric \
  --text fixtures/numeric/report.txt \
  --records fixtures/numeric/records.json --strict
```

The records file has one entry per numeric claim with `quote`, `value`, and the
six fields `domain_unit`, `discretization`, `solver_tolerance`, `mode_version`,
`uncertainty`, `premises`. The gate reports missing fields (by P-N code), a
quote that does not occur in the text, and — with `--strict` — numbers in the
text that are neither covered by a quote nor listed in `allow_unclaimed`.
Exit code 0 means every record is complete; 1 means incomplete; 2 means bad
input. It does not verify that the number is true. The fixture lives in
`fixtures/numeric/` and the tests in `tests/test_numeric.py`.
