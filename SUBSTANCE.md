# Substance

## What an expert learns

On Office-Caltech10 SURF with a linear SVM, a covariance from the wrong domain recovers 1.03 of CORAL's 1.76-point gain over no adaptation, and the target's own covariance adds 0.73 points (95 percent interval 0.48 to 0.98) on top, a registered tie at the 1.0-point margin over 240 trials.

## Strongest objection

The setup is not the paper's. Our linear no-adaptation baseline sits 5.5 points above Table 1's printed 37.8, and the released code's default RBF kernel lands at 39.98 on 60 development trials, so a small CORAL gain may belong to the linear SVM and not to CORAL. Two more points weaken the control: on D->A and D->C the placebo came within an alignment residual of 0.5 of the target in 40 of 480 pairs, and every chosen C sat at 0.001 or 0.01, with 0.001 at the bottom of the grid. What answers part of it: CORAL still beats no adaptation on 12 of 12 shifts, and without D->A and D->C the result is 0.70 (0.41 to 0.99), still a tie. The RBF arms and a wider C grid are unrun.

## Auditor verdict

Accept (auditor stage, 2026-12-02, quick depth). The package answers a sealed question with a control and a registered decision rule, and it reports the missed target plainly: 0.73 points (0.48 to 0.98) over 240 trials, a tie at the 1.0-point margin, with the placebo's 1.03-point gain over no adaptation beside it. All 14 claims trace to result files that a separate validator recomputed (17 of 17 checks, 8 of 8 planted corruptions rejected) and that a clean rerun reproduced byte for byte. The objection above limits how far the tie carries (linear SVM, SURF features, 2 of 12 shifts with a near-target placebo), and each of those limits is stated next to the number it limits.
