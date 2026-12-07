# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointers. The machine-readable copy is claims.json; the two hold the same 14 claims.

## C1

Over 240 trials on the 12 Office-Caltech10 shifts, CORAL beat a placebo covariance from the wrong domain by 0.73 points (95 percent interval 0.48 to 0.98).

- Label: clean rerun
- Evidence: `results/extension-run-1/summary.json#/primary/estimate`; `results/extension-run-1/summary.json#/primary/ci95`; `results/rerun.json#/result/matched`
- Display values: 240, 12, 0.73, 95, 0.48, 0.98

## C2

The registered decision is a tie: the interval sits inside the 1.0-point equivalence margin, so the predicted drop of at least 1.0 point was not found.

- Label: clean rerun
- Evidence: `results/extension-run-1/summary.json#/decision`; `PROTOCOL.md#Analysis plan`
- Display values: 1.0

## C3

The interval's half-width is 0.25 points, under the 0.5-point precision floor set before the run.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/recomputed/ci95`; `PROTOCOL.md#Evaluation cohort`
- Display values: 0.25, 0.5

## C4

CORAL beat the placebo on 8 of 12 shifts and in 159 of 240 trials.

- Label: clean rerun
- Evidence: `results/extension-run-1/summary.json#/primary/shifts_positive`; `results/extension-validation.json#/recomputed/diagnostic_counts/coral_above_placebo_trials`
- Display values: 8, 12, 159, 240

## C5

Against a linear SVM with no adaptation, CORAL gained 1.76 points (1.46 to 2.06) and the placebo 1.03 points (0.79 to 1.27).

- Label: clean rerun
- Evidence: `results/extension-run-1/summary.json#/secondary/coral_minus_na`; `results/extension-run-1/summary.json#/secondary/placebo_minus_na`
- Display values: 1.76, 1.46, 2.06, 1.03, 0.79, 1.27

## C6

CORAL beat no adaptation on 12 of 12 shifts, the ordering the paper reports.

- Label: clean rerun
- Evidence: `results/extension-run-1/summary.json#/secondary/coral_minus_na/shifts_positive`; `BASELINE_FIDELITY.md#Reported`
- Display values: 12

## C7

Arm means over 240 trials: no adaptation 43.32, placebo 44.35, CORAL 45.09 percent.

- Label: clean rerun
- Evidence: `results/extension-validation.json#/recomputed/diagnostic_counts/arm_means`
- Display values: 240, 43.32, 44.35, 45.09

## C8

The paper's Table 1 reports 12-shift averages of 37.8 for no adaptation and 46.7 for CORAL, a gap of 8.9 points; our linear no-adaptation baseline is 5.5 points above its printed value, outside the 3.0-point tolerance, and our CORAL is 1.6 points below, inside it.

- Label: clean rerun
- Evidence: `BASELINE_FIDELITY.md#Reported`; `BASELINE_FIDELITY.md#Tolerance`; `results/extension-validation.json#/recomputed/diagnostic_counts/arm_means`
- Display values: 1, 12, 37.8, 46.7, 8.9, 5.5, 3.0, 1.6

## C9

The released code's default RBF kernel for no adaptation gave 39.98 on a 60-trial development slice, close to the printed 37.8.

- Label: clean rerun
- Evidence: `BASELINE_FIDELITY.md#Verdict`; `results/rerun.json#/baseline_dev`
- Display values: 39.98, 60, 37.8

## C10

In 40 of 480 placebo pairs, all on D->A and D->C, the placebo covariance came within an alignment residual of 0.5 of the target; without those 2 shifts the result is 0.70 points (0.41 to 0.99).

- Label: authored diagnostic
- Evidence: `results/extension-validation.json#/recomputed/diagnostic_counts/close_pairs`; `results/extension-run-1/summary.json#/secondary/primary_without_close_shifts`
- Display values: 40, 480, 0.5, 2, 0.70, 0.41, 0.99

## C11

Cross-validation picked C = 0.001 or 0.01 in every arm and trial, and 0.001 is the lowest value in the grid.

- Label: authored diagnostic
- Evidence: `results/extension-validation.json#/recomputed/diagnostic_counts/c_counts`
- Display values: 0.001, 0.01

## C12

A separately written validator recomputed the result from the trial records: 17 of 17 checks passed and 8 of 8 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`; `results/extension-validation.json#/corruption_tests`
- Display values: 17, 8

## C13

A clean rerun reproduced all 240 trial records byte for byte, with the same decision.

- Label: clean rerun
- Evidence: `results/rerun.json#/result/trials_jsonl_byte_identical`; `results/rerun.json#/result/decision`
- Display values: 240

## C14

Not run: the placebo test with the code's RBF kernel, its kernel CORAL or deep features, and the other Table 1 methods.

- Label: unrun
- Evidence: `PROTOCOL.md#Validation scope`; `PROTOCOL.md#Unrun`
- Display values: 1
