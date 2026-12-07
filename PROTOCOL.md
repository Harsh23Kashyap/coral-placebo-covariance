# Protocol: does CORAL need the target's covariance? A placebo-covariance test on Office-Caltech10 SURF

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 after the development-slice baseline (BASELINE_FIDELITY.md) and before any accuracy of the placebo arm or any trial of the evaluation cohort was seen (results/exposure-ledger.md). Sealed with `python3 -m prt seal` into results/freeze.json, which hashes this file, the runner, the library, the tests and the lockfile.

## Question

On the Table 1 protocol of Sun, Feng and Saenko (AAAI 2016), does the CORAL gain depend on re-coloring the whitened source with the target domain's own covariance, or does the covariance of an unrelated Office-Caltech10 domain give the same accuracy?

## Hypothesis

CORAL's gain comes from aligning the source to the target's covariance (the paper's explanation). Prediction: replacing cov(Xt) + I with the covariance of a domain that is neither source nor target lowers the 12-shift mean accuracy by at least 1.0 point.

## Data

- Office-Caltech10 SURF features, 800-bin histograms, 4 domains: Amazon 958, Caltech10 1,123, DSLR 157 and Webcam 295 images, 10 classes. Files and sha256 values in FEASIBILITY.md; origin in SOURCES.md.
- Preprocessing: L1 row normalization, then per-dimension z-score (population standard deviation), each domain separately.

## Evaluation cohort

- Rule fixed now: all 12 shifts, 20 trials per shift (240 trials), source samples drawn with numpy SeedSequence([157900, shift index, trial]), shift order A->C, A->D, A->W, C->A, C->D, C->W, D->A, D->C, D->W, W->A, W->C, W->D. Each trial samples 20 labeled images per class from Amazon, Caltech10 or Webcam, or 8 per class from DSLR, and tests on every target image.
- Development slice used before the seal: 5 trials per shift from cohort seed 157001 (60 trials), NA and CORAL arms only. No development trial is reused; the evaluation seed differs.
- Size: the precision floor is a 95 percent half-width of at most 0.5 points on the primary endpoint. With the per-shift standard deviations of the paired CORAL minus NA difference on the development slice (0.85 to 7.82 points, sum of variances 108.6), the smallest cohort that clears it is 12 trials per shift (projected half-width 0.49). Those deviations come from only 5 trials each, so the cohort uses 20 trials per shift, the paper's own count. Projected half-width 0.38; the floor still holds if the realized variance is up to 1.7 times the planning value.

## Methods

Per trial, on the same source sample and the same 2-fold cross-validation seed:

- NA: linear SVM (scikit-learn SVC, LIBSVM) on raw source features, C from {0.001, 0.01, 0.1, 1, 10, 100} by stratified 2-fold cross-validation on the source sample, ties to the smaller C.
- CORAL (treatment): A = (cov(Xs) + I)^(-1/2) (cov(Xt) + I)^(1/2), Xt being all target features; linear SVM trained on Xs A, C from {0.001, ..., 10000}, applied to raw target features.
- Placebo (control): for each of the 2 domains P that are neither source nor target, A_P = (cov(Xs) + I)^(-1/2) (cov(Xp) + I)^(1/2), with Xp a random subsample of P of size min(n_target, n_P), drawn fresh per trial from the trial's generator. Same SVM and C grid as CORAL. The trial's placebo accuracy is the mean over the 2 placebo domains.
- Mechanism check: for CORAL and for each placebo, the alignment residual ||A' Cs A - Ct||_F / ||Cs - Ct||_F against the full target covariance. CORAL's is 0 by construction (9.4e-15 on a development trial). A placebo with a residual under 0.5 is too close to the target to serve as a control; shifts where that happens are listed, and the primary endpoint is also reported without them. On full-domain covariances the placebo distances range from 0.56 to 1.79, so no shift is expected to fall under 0.5.

Runner: `scripts/run_extension.py` (library `src/coral_da.py`, arithmetic `src/analysis.py`, tests `tests/test_coral_da.py`). It refuses to start without an intact seal and refuses to write into an existing output directory.

## Control

The placebo arm: the same whitening and re-coloring operation, the same unlabeled-data access and no more unlabeled images than the real target, but from the wrong domain. It is the strongest equally informed alternative to the target covariance. When the placebo domain is smaller than the target (for example DSLR, 157 images, as placebo for A->C), it has fewer images than the target, which can only favor CORAL; that direction is stated with the result.

## Primary endpoint

The 12-shift mean of per-trial paired differences, CORAL accuracy minus placebo accuracy, in percentage points, each shift weighted 1/12. Numerical target for the hypothesis: at least 1.0 point with the 95 percent interval above 0.

## Analysis plan

- Independent unit: the trial (one random source sample), paired across arms within the trial. Trials are nested in shifts. Shifts share domains, so they are not independent; they are treated as 12 fixed strata (the whole benchmark), and the result is claimed for these 12 shifts only.
- Estimate and interval: stratified mean of the per-shift mean differences; standard error sqrt(sum over shifts of var_s / n_s) / 12 with the sample variance (ddof 1); normal 95 percent interval (z 1.96). Implemented in `src/analysis.py`.
- Minimum detectable effect at 20 trials per shift: about 0.54 points (80 percent power, two-sided 0.05), from the development standard deviations.
- Discordant-pair floor: pooled over the cohort, the count of test images where exactly one of CORAL and a placebo is right must be at least 200; below it the outcome is "no contrast", since the arms predict alike.
- Equivalence margin for a tie: plus or minus 1.0 point.
- Decision, in this order: discordant count under 200 gives "no contrast"; half-width over 0.5 gives "inconclusive: CI wider than the precision floor"; estimate at least 1.0 with lower bound above 0 gives "target-specific gain"; estimate at most -1.0 with upper bound below 0 gives "placebo better"; interval inside (-1.0, 1.0) gives "tie: no target-specific gain"; anything else is "inconclusive".
- Seeds: cohort seed 157900 as above; the cross-validation seed of each trial is drawn from its generator. No reseeding or reruns into the same directory.

## Secondary measures

- CORAL minus NA and placebo minus NA, same stratified estimator, to place the placebo between NA and CORAL, and the count of shifts out of 12 with CORAL above NA (the paper's ordering).
- Per-shift mean differences and the number of shifts out of 12 where CORAL beats the placebo.
- Alignment residuals per arm, the list of shifts with a placebo residual under 0.5, and the primary endpoint without those shifts.
- Chosen C values per arm.

## Costs

The development slice took 36.2 s for 60 trials of 4 arms plus the DSLR variants. The sealed run has 240 trials of 4 SVM selections each plus two extra 800 x 800 eigendecompositions per trial; estimate under 5 minutes of CPU, to be measured. It runs through `python3 -m prt heavy` with a gzip receipt.

## Rerun tolerance

A clean rerun in a fresh environment from uv.lock with the same seeds should reproduce every per-trial accuracy exactly. Tolerance: primary estimate within 0.05 points and identical decision; per-trial accuracies may differ only if the BLAS build changes, in which case at most 1 of 240 trials may differ by more than one test image per arm. Timings are excluded.

## Failure handling

- A crash or timeout keeps its output directory, log and receipt; the fix goes into AMENDMENT-1.md and a new run directory (results/extension-run-2), never into the first.
- If the realized half-width exceeds 0.5, the result is reported as inconclusive at registered size; no trials are added under this protocol.
- If a later stage finds a defect in the sealed code, the sealed run stays on record next to the amended one.

## Validation scope

- A separate validator, written by a different agent, recomputes the primary endpoint and decision from trials.jsonl, PROTOCOL.md and the paper's accuracy definition without importing the producer modules, with corruption tests (swapped arms, dropped shift).
- Not validated: whether the result carries over to deep features (Table 2), to other benchmarks, or to the code's RBF NA and precomputed-kernel CORAL.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./scripts/with_receipt.py ./results/extension-run-1-receipt.json.gz -- ./environment/.venv/bin/python ./scripts/run_extension.py --out ./results/extension-run-1`
- The full 20-trial reproduction of Table 1's NA and CORAL rows; the evaluation cohort's NA and CORAL arms give it as a secondary measure.
- The other Table 1 baselines (SVMA, DAM, GFK, TCA, SA), the deep-feature tables and any novelty search beyond the two papers read.
