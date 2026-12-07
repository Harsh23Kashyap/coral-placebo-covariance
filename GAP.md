# Gap: Return of Frustratingly Easy Domain Adaptation (Sun, Feng and Saenko, AAAI 2016)

## Demonstrated

- Method: CORAL maps labeled source features with A = (cov(Xs) + I)^(-1/2) (cov(Xt) + I)^(1/2). The first factor whitens the source, the second re-colors it with the covariance of the unlabeled target. A linear SVM is trained on the mapped source and applied to raw target features.
- Table 1, Office-Caltech10 SURF (800-bin histograms, z-scored per domain), 20 random source samples per shift: CORAL averages 46.7 percent against 37.8 for no adaptation (NA), and is higher than NA on 12 of 12 shifts. It is also higher than SVMA, DAM, GFK, TCA and SA on the 12-shift average (best single value on 6 of 12 shifts).
- Tables 2 to 5 repeat the comparison on AlexNet features (6 Office-31 shifts), a larger training protocol (Table 3), the Cross-Dataset Testbed (Table 4) and Amazon review text (4 shifts).
- Assumptions: all unlabeled target images are available at training time and the same images are the test set (transductive). Features are z-scored within each domain before the covariances are taken. Lambda is fixed at 1; Figure 3 checks lambda only on two Office-31 deep-feature tasks.
- The paper explains the gain by alignment of second-order statistics: Figure 2 illustrates that the source covariance is replaced by the target's. No measured row isolates that step.

## Reproducible here

- The NA and CORAL rows of Table 1, at the paper's own scale, on a laptop CPU: 4 feature files of 306 KB, 12 shifts, at most 200 training images of dimension 800 per trial.
- The reimplementation is fresh Python (`src/coral_da.py`); the released MATLAB code has no license and stays a private reference.
- Not reproducible here at quick depth: the other baseline rows (SVMA, DAM, GFK, TCA, SA), which would each need their own implementation, and the deep-feature tables, which use different data.

## Weakness

- Mechanism not isolated: Table 1 compares CORAL with NA, so it cannot tell whether the gain needs the target's covariance in particular or comes from whitening and re-coloring with any SURF covariance. Z-scored bag-of-words features from one shared 800-word codebook may have similar correlation structure in every domain; if so, a covariance from an unrelated domain would serve as well, and "alignment to the target" would not be the explanation.
- Paper and released code differ in three places that can move the NA and CORAL rows: the DSLR source sample (8 per class in the text, up to 20 in the code), the NA kernel (linear in the text, LIBSVM's default RBF in the code) and the CORAL classifier (features Xs A in the text, a precomputed kernel Xs A Xs' in the code).
- No spread is reported for Table 1, so per-shift gaps under 2 points (C->D: 1.3) cannot be judged against trial noise from the paper alone.

## Prior work

- Inside the paper: Figure 2(d) argues that whitening both domains fails, and Figure 3 varies lambda. Neither replaces the target covariance with another domain's.
- Later work: not searched (quick depth). The closest work met in the reading is Subspace Alignment (Fernando, Habrard, Sebban and Tuytelaars, ICCV 2013), which aligns source and target PCA subspaces rather than covariances and is the paper's SA baseline. Whether a later paper already ran a wrong-domain covariance control is unknown here.

## Outcomes

- Useful either way:
  - CORAL with the target covariance beats CORAL with a placebo covariance by at least 1.0 point on the 12-shift mean, with the 95 percent interval above 0. This supports the alignment explanation on this benchmark.
  - The 95 percent interval of that difference lies inside plus or minus 1.0 point. The gain on Table 1 then does not depend on target statistics, and the alignment explanation is not supported here.
- Tie: the interval inside plus or minus 1.0 point is the tie, and it is a reportable result.
- Failure: the baseline does not reproduce the reported ordering (CORAL above NA), the interval is wider than the precision floor, or the placebo covariance turns out nearly equal to the target's, so the control has no contrast. Each is stated, not reworked into a positive result.
