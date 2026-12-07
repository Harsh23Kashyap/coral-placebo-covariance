# Exposure ledger

What was seen before the protocol seal, so the reader can judge how far the hypothesis was shaped by results.

| When (2026-12-02) | What was seen | Data touched | Used for |
|---|---|---|---|
| Reading stage | Table 1 to 5 and Figure 3 of the paper | none locally | GAP.md, IDEAS.md |
| Reading stage | Shapes and class counts of the 4 SURF files | all 4 domains, labels and feature shapes only | SELECTION.md |
| Baseline stage | Data smoke check: zero rows, NaN count and class sizes | all 4 domains | confirming the loader |
| Baseline stage | Development slice: NA, CORAL and three code variants, 5 trials per shift, cohort seed 157001 | all 12 shifts, dev source samples, full target sets | BASELINE_FIDELITY.md verdict, the discriminating-power check |
| Baseline stage | Full-domain covariance distances Frobenius norm(C_p - C_t) / norm(C_s - C_t) for every placebo domain (0.56 to 1.79); no labels and no accuracies | unlabeled features of all 4 domains | checking that the placebo has contrast before the seal |
| Baseline stage | One CORAL matrix from development trial A->C 0: finiteness and alignment residual | dev source sample | ruling out the matmul warnings |

Not seen before the seal: any accuracy of the placebo-covariance arm, and any trial drawn from the evaluation cohort seed.
