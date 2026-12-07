# Ideas

## Candidates

1. Placebo covariance control. Re-color the whitened source with the covariance of a domain that is neither the source nor the target, with no more unlabeled images than the real target has. Same operation, same amount of unlabeled data, wrong domain. It tests the paper's stated mechanism directly and costs about two extra SVM fits per trial.
2. Target sample efficiency. Estimate the target covariance from k unlabeled target images (for example k in {20, 50, 150}) instead of all of them, and find the smallest k that keeps the CORAL gain. Useful in practice, but it measures how many target images the method needs rather than whether target statistics are what helps.
3. Inductive split. Estimate the target covariance on one half of the target images and test on the other half, to measure how much of Table 1 depends on the transductive setting, in which the covariance and the test set are the same images.

## Novelty check

- Not searched (quick depth). No citing papers or later work were searched for this package.
- Closest paper met in the reading: Subspace Alignment (Fernando, Habrard, Sebban and Tuytelaars, "Unsupervised visual domain adaptation using subspace alignment", ICCV 2013), the paper's SA baseline. It aligns subspaces, not covariances, and reports no wrong-domain control.
- Inside the CORAL paper itself, Figure 2(d) (whitening both domains) is an illustration with no number, and Figure 3 varies only lambda.
- So candidate 1 is new relative to the two papers read, and nothing beyond them is claimed.

## Chosen hypothesis

Candidate 1.

- Hypothesis: CORAL's gain over NA on the Table 1 protocol comes from aligning the source to the target's own covariance. If that is the mechanism, replacing the target covariance with the covariance of an unrelated Office-Caltech10 domain removes at least 1.0 point of accuracy on the 12-shift mean.
- Mechanism link: CORAL's training data ends with covariance exactly cov(Xt) + I. With the placebo, it ends with the placebo domain's covariance, which differs from the target's. The mechanism check in PROTOCOL.md measures that difference, ||A' Cs A - Ct||_F / ||Cs - Ct||_F, for both arms, so a tie cannot come from a placebo that happens to equal the target.
- Outcomes that can be told apart:
  - Target-specific gain: CORAL minus placebo at least 1.0 point, 95 percent interval above 0.
  - No target-specific gain: 95 percent interval inside plus or minus 1.0 point.
  - Placebo better: placebo minus CORAL at least 1.0 point, interval below 0.
  - Anything else is inconclusive, as is any interval wider than the precision floor of plus or minus 0.5 points.
