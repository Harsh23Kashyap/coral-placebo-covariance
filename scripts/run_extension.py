"""Sealed runner for PROTOCOL.md: CORAL with the target covariance against CORAL with a placebo covariance.

Refuses to start unless results/freeze.json exists and every sealed file is unchanged, and refuses to write into an
existing output directory.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

import analysis  # noqa: E402
import coral_da as cd  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_SEED = 157900
TRIALS = 20


def require_seal(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit("refusing to run: sealed files changed: " + "; ".join(changed))


def placebo_domains(s, t):
    return [k for k in "ACDW" if k not in (s, t)]


def run_trial(data, color, cov_full, si, s, t, trial):
    xs_all, ys_all = data[s]
    xt, yt = data[t]
    rng, cv_seed = cd.trial_rng(EVAL_SEED, si, trial)
    idx = cd.sample_source(ys_all, cd.PAPER_PER_CLASS[s], rng)
    xs, ys = xs_all[idx], ys_all[idx]
    a = cd.coral_matrix(xs, color[t])
    na_pred, na_c, _ = cd.svm_features(xs, ys, xt, cd.C_GRID_NA, cv_seed)
    co_pred, co_c, _ = cd.svm_features(xs @ a, ys, xt, cd.C_GRID_CORAL, cv_seed)
    co_ok = co_pred == yt
    rec = {"shift": f"{s}->{t}", "trial": trial, "n_train": int(idx.size), "n_test": int(yt.size),
           "na_linear": float(np.mean(na_pred == yt) * 100), "na_C": na_c,
           "coral_linear": float(np.mean(co_ok) * 100), "coral_C": co_c,
           "coral_residual": cd.alignment_residual(xs, a, cov_full[t]), "placebo": {}}
    for p in placebo_domains(s, t):
        xp = data[p][0]
        m = min(xt.shape[0], xp.shape[0])
        sub = rng.choice(xp.shape[0], size=m, replace=False)
        ap = cd.coral_matrix(xs, cd.sym_power(cd.reg_cov(xp[sub]), 0.5))
        p_pred, p_c, _ = cd.svm_features(xs @ ap, ys, xt, cd.C_GRID_CORAL, cv_seed)
        p_ok = p_pred == yt
        rec["placebo"][p] = {"acc": float(np.mean(p_ok) * 100), "C": p_c, "n_cov": int(m),
                             "residual": cd.alignment_residual(xs, ap, cov_full[t]),
                             "coral_only_right": int(np.sum(co_ok & ~p_ok)),
                             "placebo_only_right": int(np.sum(p_ok & ~co_ok))}
    rec["placebo_mean"] = float(np.mean([v["acc"] for v in rec["placebo"].values()]))
    return rec


def summarize(records):
    diffs, gaps, pna = {}, {}, {}
    discordant = 0
    for r in records:
        diffs.setdefault(r["shift"], []).append(r["coral_linear"] - r["placebo_mean"])
        gaps.setdefault(r["shift"], []).append(r["coral_linear"] - r["na_linear"])
        pna.setdefault(r["shift"], []).append(r["placebo_mean"] - r["na_linear"])
        discordant += sum(v["coral_only_right"] + v["placebo_only_right"] for v in r["placebo"].values())
    primary = analysis.stratified_mean_ci(diffs)
    close = sorted({r["shift"] for r in records for v in r["placebo"].values() if v["residual"] < 0.5})
    out = {"primary_endpoint": "12-shift mean of per-trial (CORAL - placebo mean) accuracy, points",
           "primary": primary, "discordant_predictions": discordant,
           "decision": analysis.decide(primary, discordant),
           "secondary": {"coral_minus_na": analysis.stratified_mean_ci(gaps),
                         "placebo_minus_na": analysis.stratified_mean_ci(pna),
                         "shifts_with_placebo_residual_below_0.5": close}}
    if close and len(close) < len(diffs):
        out["secondary"]["primary_without_close_shifts"] = analysis.stratified_mean_ci(
            {k: v for k, v in diffs.items() if k not in close})
    return out


def run(pkg, out_dir, trials, data_dir):
    require_seal(pkg)
    os.makedirs(out_dir, exist_ok=False)
    data = {k: cd.load_domain(data_dir, k) for k in cd.DOMAINS}
    cov_full = {k: cd.reg_cov(x) for k, (x, _) in data.items()}
    color = {k: cd.sym_power(c, 0.5) for k, c in cov_full.items()}
    started = time.time()
    records = []
    with integrity.open_new(os.path.join(out_dir, "trials.jsonl")) as rows:
        for si, (s, t) in enumerate(cd.SHIFTS):
            for trial in range(trials):
                rec = run_trial(data, color, cov_full, si, s, t, trial)
                records.append(rec)
                rows.write(json.dumps(rec) + "\n")
                rows.flush()
                integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                                          {"shift": rec["shift"], "trial": trial, "seconds": round(time.time() - started, 2)})
    summary = summarize(records)
    summary.update({"trials_per_shift": trials, "cohort_seed": EVAL_SEED, "seconds": round(time.time() - started, 1)})
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--trials", type=int, default=TRIALS)
    p.add_argument("--data-dir", default=os.path.join(PKG, "private/upstream/CORAL_Source_Code/CORAL_Source_Code/data"))
    a = p.parse_args()
    s = run(PKG, a.out, a.trials, a.data_dir)
    print(json.dumps({"decision": s["decision"], "estimate": s["primary"]["estimate"], "ci95": s["primary"]["ci95"]}))


if __name__ == "__main__":
    main()
