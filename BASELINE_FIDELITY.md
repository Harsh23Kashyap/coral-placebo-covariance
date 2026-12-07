# Baseline fidelity: CORAL and NA on Office-Caltech10 SURF (Table 1)

Sections Reported, Ours and Tolerance were written on 2026-12-02 before the first baseline run. The Verdict was added after it.

## Reported

- Source: Table 1 (page 6) of arXiv 1511.05547v2, read from the LaTeX source. Accuracy in percent, mean over 20 random trials per shift, no spread reported.
- 12-shift averages: NA 37.8 and CORAL 46.7, a gap of 8.9 points. CORAL is higher than NA on 12 of 12 shifts.
- Per-shift NA and CORAL values:

| Shift | NA | CORAL | Gap |
|---|---|---|---|
| A->C | 35.8 | 40.3 | 4.5 |
| A->D | 33.1 | 38.3 | 5.2 |
| A->W | 24.9 | 38.7 | 13.8 |
| C->A | 43.7 | 47.2 | 3.5 |
| C->D | 39.4 | 40.7 | 1.3 |
| C->W | 30.0 | 39.2 | 9.2 |
| D->A | 26.4 | 38.1 | 11.7 |
| D->C | 27.1 | 34.2 | 7.1 |
| D->W | 56.4 | 85.9 | 29.5 |
| W->A | 32.3 | 37.8 | 5.5 |
| W->C | 25.7 | 34.6 | 8.9 |
| W->D | 78.9 | 84.9 | 6.0 |

- The authors release code (unlicensed MATLAB) but no per-trial outputs, logs or result files for Table 1, so no released-output replay is possible. The baseline is a fresh run of a Python reimplementation.

## Ours

- Implementation: `src/coral_da.py`, a fresh Python reimplementation (numpy 2.2.6, scipy 1.15.3, scikit-learn 1.7.2, whose SVC wraps LIBSVM). No MATLAB, and no upstream code copied.
- Preprocessing: L1 row normalization, then per-dimension z-score with the population standard deviation, applied to each domain separately. This follows the released code; the paper states only the z-score.
- Main configuration, as the paper describes it:
  - Source sample per trial: 20 images per class for Amazon, Caltech10 and Webcam, 8 per class for DSLR. The whole target domain is the test set.
  - NA: linear-kernel SVM on the raw source features.
  - CORAL: A = (cov(Xs) + I)^(-1/2) (cov(Xt) + I)^(1/2), lambda = 1, Xt being all target features. A linear-kernel SVM is trained on Xs A and applied to the raw target features.
  - C chosen by stratified 2-fold cross-validation on the source sample, ties to the smaller C, over {0.001, 0.01, 0.1, 1, 10, 100} for NA and {0.001, ..., 10000} for CORAL. The grids come from the released code; the paper cites only the model selection approach of the SA paper.
- Code variants, each changing one thing, run on the same trials to settle the three open questions from the reading stage:
  - `na_rbf_code`: NA with an RBF kernel and gamma = 1/800, which is LIBSVM's default when no kernel flag is given.
  - `coral_kernel_code`: CORAL with the released code's precomputed kernel, K_train = Xs A Xs' and K_test = Xt A' Xs'.
  - `na_linear_d20` and `coral_linear_d20` (DSLR-source shifts only): min(20, class size) images per class, as the released code samples.
- Development slice only: 5 trials per shift on all 12 shifts (60 trials), seeds from cohort seed 157001. The evaluation cohort in PROTOCOL.md uses a different cohort seed, so its source samples are drawn fresh.
- Seeds are fixed through numpy SeedSequence; the released code's MATLAB randperm is unseeded, so trial-level agreement with the paper is not expected, only agreement of averages.

## Tolerance

Stated before the run:

- Ordering: CORAL (main configuration) above NA (main configuration) on the 12-shift average, and on at least 10 of 12 shifts. The paper's C->D gap is only 1.3 points, so one or two flips at 5 trials per shift are within noise.
- Level: each 12-shift average within 3.0 points of the reported value (NA 34.8 to 40.8, CORAL 43.7 to 49.7). This allows for fold assignment, solver and seed differences plus about 0.5 points of sampling error at 5 trials per shift.
- Decision rules:
  - Both rules met by the main configuration: it becomes the baseline for the protocol.
  - Main configuration misses a level but a code variant meets it: the variant that meets it is reported, and the protocol uses the main configuration only if its ordering still holds; the miss is stated beside every later result.
  - Ordering fails in every configuration: the baseline is recorded as not reproduced and the extension is not registered.

## Verdict

Run on 2026-12-02 through `python3 -m prt heavy` (queued 05:18:32, started 05:25:21 when a slot freed), 60 trials in 36.2 s. Label: actual local execution, development slice only. Outputs: `results/baseline-dev/trials.jsonl`, `results/baseline-dev/progress.jsonl`, receipt `results/baseline-dev-receipt.json.gz`, log `results/baseline-dev.log`.

12-shift averages over 5 trials per shift, in percent:

| Arm | Ours | Reported | Within 3.0 points |
|---|---|---|---|
| NA, linear (main) | 43.51 | 37.8 | no (+5.7) |
| CORAL, linear on Xs A (main) | 45.43 | 46.7 | yes (-1.3) |
| NA, RBF gamma 1/800 (code default) | 39.98 | 37.8 | yes (+2.2) |
| CORAL, precomputed kernel Xs A Xs' (code) | 45.79 | 46.7 | yes (-0.9) |

- Ordering, main configuration: CORAL above NA on the average (gap 1.92 points, 95 percent interval 1.16 to 2.68 over 60 trials) and on 11 of 12 shifts; A->C goes the other way (38.95 against 39.29). The ordering rule (average, and at least 10 of 12) is met.
- Level, main configuration: CORAL is within tolerance; NA is not. Our linear NA is 5.7 points above the printed NA row.
- The code's RBF default reproduces the printed NA row closely on several shifts (A->W 24.75 against 24.9, A->D 33.12 against 33.1, C->W 29.29 against 30.0, W->C 25.11 against 25.7, W->D 78.34 against 78.9). This development-slice pattern is consistent with Table 1's NA row coming from LIBSVM's default RBF kernel rather than a linear SVM. It answers the second open question only provisionally, on 5 trials per shift.
- DSLR sample size: with min(20, class size) per class (147 images instead of 80), linear CORAL gives D->W 85.36, D->A 37.85 and D->C 33.71, closer to the printed 85.9, 38.1 and 34.2 than the 8-per-class values (80.47, 36.53, 33.75). Consistent with Table 1's DSLR-source rows using the code's sampling.
- Decision under the rules stated above: main configuration misses one level, and code variants meet it. The main configuration's ordering holds, so the protocol uses the main configuration (linear SVM in every arm, 8 DSLR images per class). The NA level miss is stated beside every later result: against a linear NA, the CORAL gain on this slice is 1.9 points, not the printed 8.9.
- Numerics: numpy 2.2.6 prints divide-by-zero and overflow RuntimeWarnings from matmul throughout the log. A check on one development trial gave a finite A and ||A' Cs A - Ct||_F / ||Cs - Ct||_F of 9.4e-15, and scikit-learn would have refused any non-finite training matrix, so the warnings did not change any number.
