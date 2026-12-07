# Findings

Question: does CORAL (Sun, Feng and Saenko, AAAI 2016, arXiv 1511.05547v2) need the target domain's own covariance? Setting: Office-Caltech10 SURF features, the 12 shifts of the paper's Table 1, 20 trials per shift (240 trials), cohort seed 157900, a linear SVM in every arm. Label: actual local execution, checked by a separately implemented local validation and by a clean rerun that matched exactly.

## Primary result

- Primary endpoint, the 12-shift mean of per-trial CORAL accuracy minus placebo accuracy: 0.73 points (SE 0.126), 95 percent interval 0.48 to 0.98, over 240 trials.
- Registered decision: "tie: no target-specific gain". The interval lies inside the registered 1.0-point equivalence margin. Its half-width, 0.25, is under the 0.5-point precision floor, so the result is a tie and not inconclusive.
- The hypothesis predicted a drop of at least 1.0 point when the target covariance is replaced. That target was missed by 0.27 points.
- The interval excludes 0. The target's own covariance does help, by less than a point.
- CORAL beat the placebo on 8 of 12 shifts and in 159 of 240 trials (2 ties). Per-shift means run from -1.83 (A->D) to 4.75 (D->W). CORAL and a placebo disagreed on 29,916 test predictions, against a floor of 200.

## The control beside it

- Placebo: the same whitening and re-coloring, using the covariance of one of the 2 domains that are neither source nor target, with no more images than the target has. A trial's placebo accuracy is the mean over those 2 domains.
- Against no adaptation (NA, linear SVM): CORAL minus NA is 1.76 points (1.46 to 2.06), positive on 12 of 12 shifts. Placebo minus NA is 1.03 points (0.79 to 1.27), positive on 8 of 12.
- In this setup, a covariance from the wrong domain recovers 1.03 of CORAL's 1.76-point gain over NA. Arm means over 240 trials, in percent: NA 43.32, placebo 44.35, CORAL 45.09.

## Baseline fidelity, stated beside every result

- Table 1 of the paper reports 12-shift averages of NA 37.8 and CORAL 46.7, a gap of 8.9 points. Our linear NA is 43.32: 5.5 points above the printed value, outside the 3.0-point tolerance written before the baseline ran. Our CORAL is 45.09: 1.6 points below, inside it. The ordering holds, with CORAL above NA on 12 of 12 shifts.
- We read this as a difference in setup. The paper describes a linear SVM. The released code calls LIBSVM without a kernel flag, and LIBSVM then defaults to an RBF kernel. On the development slice (5 trials per shift, 60 trials) that RBF NA gave 39.98 and the code's precomputed-kernel CORAL gave 45.79, both inside tolerance. The protocol keeps a linear SVM in every arm, so against a linear NA the CORAL gain here is 1.76 points, not 8.9.
- DSLR as source uses 8 images per class, as the paper describes; the released code samples up to 20. On the development slice the 20-per-class variant brought D->W to 85.36, against the printed 85.9.

## What failed or did not go as registered

- The hypothesis needed a drop of at least 1.0 point; the estimate is 0.73.
- The protocol expected no placebo to come within an alignment residual of 0.5 of the target covariance, because on full-domain covariances the distances run from 0.56 to 1.79. In the run, 40 of 480 placebo-trial pairs fell under 0.5: Caltech10 as placebo for D->A (20 of 20 trials, 0.42 to 0.46) and Amazon as placebo for D->C (20 of 20, 0.42 to 0.45). The run measures residuals from the trial's source sample and placebo subsample, not from full domains; that difference was not checked further. Without D->A and D->C the primary is 0.70 (0.41 to 0.99), positive on 6 of 10 shifts, also inside the 1.0 margin.
- In 12 of 24 shift-placebo pairs the placebo covariance used fewer images than the target (DSLR as placebo in 6, Webcam in 4, Amazon in 2). This can only favor CORAL.
- Cross-validation picked C = 0.001 or 0.01 in every arm and every trial: NA 28 and 212 of 240, CORAL 18 and 222 of 240, placebo 56 and 424 of 480. 0.001 is the lowest value in both grids, so a grid that goes lower might change all three arms.
- The residual, size and C tallies are an authored diagnostic read from trials.jsonl and recomputed by the validator; summary.json does not hold them.

## Checks

- Separately implemented local validation (validate/validate_extension.py, standard library only, importing none of the producer code): 17 of 17 checks passed and 8 of 8 planted corruptions were rejected. It recomputed the primary, 0.7318, and the decision from trials.jsonl.
- Clean rerun in the same locked environment: trials.jsonl was byte-identical on 240 of 240 rows, the gap between primary estimates was 0.0, and the decision was the same. The development baseline rerun matched on 60 of 60 rows.
- PROTOCOL.md writes z 1.96, while the reported intervals use z 1.959964. Each bound moves by 4.5e-6 points, which does not show at 2 decimals and does not change the decision.

## Limits

- One benchmark, 12 shifts, 800-bin SURF features. The shifts share domains, so they are treated as 12 fixed strata, and the result is claimed for these 12 shifts only.
- A linear SVM in every arm. The placebo test was not run with the code's RBF NA, its precomputed-kernel CORAL, or deep features (Table 2).
- The rerun reused environment/.venv, so it does not test a rebuild from uv.lock.
- numpy 2.2.6 prints matmul RuntimeWarnings throughout the logs (8,622 lines in the run). A check on one development trial gave a finite A and an alignment residual of 9.4e-15, and every rerun value matched.

## Unrun

- The 20-trial reproduction of Table 1 with the code's RBF NA and precomputed-kernel CORAL; only the 60-trial development slice was run. The runner takes a trial count: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline_dev.py --out ./results/baseline-full --trials 20`. It reuses the development seed 157001, so its first 5 trials per shift repeat the slice.
- The placebo test with the RBF NA, the kernel CORAL, DSLR at 20 images per class, or a C grid below 0.001. No runner exists for these; each needs a new protocol and seal.
- The other Table 1 methods (SVMA, DAM, GFK, TCA, SA), the deep-feature tables, and a novelty search beyond the two papers read.
- A rerun after rebuilding the environment from environment/uv.lock.
