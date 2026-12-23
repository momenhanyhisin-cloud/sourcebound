# Sampling and model-run provenance

A design note on what a stochastic or iterative model run must record before a
number can be traced back to an execution. It complements the numeric ledger
P-N1–P-N6 in `docs/reproducibility-and-discretization.md`: that ledger records
what a reported number means and where it came from; this note records the
random draws, initialisations and resampling decisions that produced it. It is
a proposal only — no new rule pack or command is implemented here.

Source for the statistical points: A. C. Faul, *A Concise Introduction to
Machine Learning*, 2nd ed. (2025), chapters 3, 6, 8 and 9. Page numbers are PDF
pages (printed page plus 29).

## 1. Why the numeric ledger is not enough

A bootstrap interval, a cross-validation mean, an MCMC posterior mean and a
K-means partition can all be computed correctly and still fail to replicate if
the random seed, initial state, fold assignment or restart count is missing.
The number is not under-specified in its formula; it is under-specified in its
run. The book makes the dependence explicit:

- Rejection sampling has an expected number of draws equal to the constant
  c, and acceptance collapses in high dimensions (pp. 97–101).
- Importance sampling can give finite but useless estimates when weights
  concentrate on a few draws (pp. 101–103).
- MCMC samples are correlated; burn-in is not strictly required, while chain
  length and mixing matter (pp. 110–115).
- EM and K-means stop at local solutions and depend on initialisation
  (pp. 182–197).

## 2. Sampling record

For any run that draws random numbers, the following fields belong in the
run record. A field is marked required when its absence changes the reported
quantity, and recommended when it only affects interpretation.

| Field | Why | Level |
|---|---|---|
| Algorithm and library version | The same seed in two implementations need not give the same stream | required |
| Seed (or seed set) | Makes the draw reproducible | required |
| Initial state / proposal | MH and Gibbs depend on the start; importance sampling depends on the proposal | required |
| Chain length, warm-up/burn-in, thinning, number of chains | Determines effective sample size and Monte Carlo error | required |
| Acceptance rate (MH) or acceptance count (rejection) | Detects a proposal that is too wide or too narrow | recommended |
| Proposal scale and its selection rule | The book's example: acceptance rises from about 2/3 to 87% when the proposal is halved, but moves slow; doubling drops to about 43% (p. 112) | required |
| Importance weights: min/max/effective sample size or concentration | Detects weight degeneracy | required |
| Target and proposal normalising constants | Defines what the estimate is of | required |

Two reporting rules follow. First, “burn-in” is not a diagnosis: the book
notes that discarding an initial segment is not strictly required, and if a
chain has not reached its typical set, burn-in does not fix it. Second,
thinning is a variance–cost trade-off, not a correctness requirement; blocking
is the book's alternative when sample dependence is the issue (p. 115).

## 3. Model-fitting record

For iterative or stochastic fitting, record the objective and the stopping
rule, not just the final parameters.

- **K-means / GMM / EM.** Record K and how it was chosen, initialisation
  method, number of restarts, convergence tolerance, whether the final result
  is the best of the restarts, and the component ordering rule (labels are
  exchangeable). Record any likelihood singularity or empty component.
- **Cross-validation.** Record the split unit (record, document, speaker,
  time), fold count, seed, whether folds are grouped or chronological, where
  preprocessing/scaling was fitted, and whether the model was refitted per
  fold. A cross-validation score is not a single run: each fold is a separate
  fit.
- **Regularisation and feature scaling.** Record the standardiser, whether it
  was fitted inside the fold, the penalty grid, and the rule that chose λ.
  L1 and L2 penalties are not scale-invariant; unscaled features change the
  selected set.
- **Bayesian regression, RVM and Gaussian processes.** Record priors,
  initialisations, kernel family and hyperparameters, and the optimisation
  routine. A Gaussian process posterior returns to the prior mean far from
  data; if the reported claim is about extrapolation, the kernel and its
  length scale are part of the result (pp. 290–299).
- **Neural networks.** Record initialisation, optimiser and learning rate,
  batch order (or seed), early-stopping rule and the split used for early
  stopping. A training curve without an independent stopping split is not a
  validation curve.

## 4. Failure modes this catches

1. **Seed-only provenance.** A seed is recorded, but not the fold assignment,
   tokeniser version or library; the rerun differs. The seed is necessary, not
   sufficient.
2. **Shuffled preprocessing.** PCA, scaling or feature selection is fitted on
   all data before cross-validation. The folds leak and the CV mean is
   optimistic.
3. **Best-of-many without count.** Ten initialisations are run and only the
   best is reported; the run record shows one value and hides the selection.
4. **Thinning as a fix for non-mixing.** A chain that has not covered the
   target is thinned; the samples remain unrepresentative, just fewer.
5. **EM convergence reported as global optimum.** The lower bound is
   monotone (p. 193), but monotonicity says nothing about the global maximum.
6. **Latent components named without validation.** A GMM or K-means partition
   is given linguistic or causal labels; no external criterion or stability
   check is in the record.

## 5. Proposed run-record fields (S-M1–S-M8)

- **S-M1 Identity.** Code commit, library name/version, Python version and
  platform.
- **S-M2 Seed set.** Seed per process and per fold; state the RNG.
- **S-M3 Sampling.** Algorithm, proposal, start, chain length, warm-up,
  thinning, chains, acceptance and weight diagnostics.
- **S-M4 Fitting.** Objective, initialisation, restarts, tolerance, stopping
  rule, best-of count.
- **S-M5 Split.** Split unit, fold count, grouping/time rule, preprocessing
  scope, refit-per-fold flag.
- **S-M6 Complexity.** Scaling source, penalty grid, selection criterion,
  retained components, K.
- **S-M7 Stability.** Variability across seeds/restarts/folds, not just the
  selected run.
- **S-M8 Negative record.** Failed or discarded runs and the rule for
  discarding them.

These fields are designed to sit beside the numeric ledger, not replace it.
The existing `sourcebound numeric` subcommand is unchanged and still checks
P-N1–P-N6 only.

## Limits

The proposal is deliberately implementation-neutral. It does not prescribe a
specific file format, and it does not claim that recording these fields makes
a result reproducible across machines — only that an auditor can see which
decisions were made. The book does not cover modern MCMC diagnostics such as
R-hat or effective-sample-size estimators; those are named here as reporting
targets, not attributed to the source.