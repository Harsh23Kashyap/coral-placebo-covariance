"""Primary-endpoint arithmetic for PROTOCOL.md: shift-stratified mean of paired per-trial differences."""
import math

import numpy as np

Z95 = 1.959964
MARGIN = 1.0
HALF_WIDTH_FLOOR = 0.5
DISCORDANT_FLOOR = 200


def stratified_mean_ci(diffs_by_shift):
    """diffs_by_shift: {shift: [per-trial paired difference in points]}. Each shift weighs 1/12."""
    shifts = sorted(diffs_by_shift)
    k = len(shifts)
    means = [float(np.mean(diffs_by_shift[s])) for s in shifts]
    var_of_mean = [float(np.var(diffs_by_shift[s], ddof=1)) / len(diffs_by_shift[s]) for s in shifts]
    est = sum(means) / k
    se = math.sqrt(sum(var_of_mean)) / k
    return {"estimate": est, "se": se, "ci95": [est - Z95 * se, est + Z95 * se],
            "per_shift_mean": dict(zip(shifts, means)), "shifts_positive": sum(m > 0 for m in means), "shifts": k}


def trials_needed(per_shift_sd, half_width=HALF_WIDTH_FLOOR):
    """Smallest trials per shift so the 95% CI half-width of the stratified mean is at most half_width."""
    k = len(per_shift_sd)
    total_var = sum(sd ** 2 for sd in per_shift_sd)
    return math.ceil((Z95 / (half_width * k)) ** 2 * total_var)


def decide(ci, discordant, margin=MARGIN):
    lo, hi = ci["ci95"]
    est = ci["estimate"]
    if discordant < DISCORDANT_FLOOR:
        return "no contrast: the two arms predict alike on almost every test image"
    if hi - est > HALF_WIDTH_FLOOR + 1e-9:
        return "inconclusive: CI wider than the precision floor"
    if est >= margin and lo > 0:
        return "target-specific gain"
    if est <= -margin and hi < 0:
        return "placebo better"
    if -margin < lo and hi < margin:
        return "tie: no target-specific gain"
    return "inconclusive"
