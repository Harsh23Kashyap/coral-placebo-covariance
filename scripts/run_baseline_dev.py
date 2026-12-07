"""Baseline on the development slice only: NA and CORAL as the paper describes them, plus the three code variants.

Runs before the protocol seal, so it checks no seal; it refuses to write into an existing output directory.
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

import coral_da as cd  # noqa: E402
from prt import integrity  # noqa: E402

DEV_SEED = 157001


def run(out_dir, trials, data_dir):
    os.makedirs(out_dir, exist_ok=False)
    data = {k: cd.load_domain(data_dir, k) for k in cd.DOMAINS}
    color = {k: cd.sym_power(cd.reg_cov(x), 0.5) for k, (x, _) in data.items()}
    gamma = 1.0 / data["A"][0].shape[1]
    started = time.time()
    with integrity.open_new(os.path.join(out_dir, "trials.jsonl")) as rows:
        for si, (s, t) in enumerate(cd.SHIFTS):
            xs_all, ys_all = data[s]
            xt, yt = data[t]
            for trial in range(trials):
                rng, cv_seed = cd.trial_rng(DEV_SEED, si, trial)
                idx = cd.sample_source(ys_all, cd.PAPER_PER_CLASS[s], rng)
                xs, ys = xs_all[idx], ys_all[idx]
                a = cd.coral_matrix(xs, color[t])
                rec = {"shift": f"{s}->{t}", "trial": trial, "n_train": int(idx.size), "arms": {}}

                def put(name, result):
                    pred, c, cv = result
                    rec["arms"][name] = {"acc": float(np.mean(pred == yt) * 100), "C": c, "cv_acc": cv}

                put("na_linear", cd.svm_features(xs, ys, xt, cd.C_GRID_NA, cv_seed))
                put("coral_linear", cd.svm_features(xs @ a, ys, xt, cd.C_GRID_CORAL, cv_seed))
                put("na_rbf_code", cd.svm_features(xs, ys, xt, cd.C_GRID_NA, cv_seed, kernel="rbf", gamma=gamma))
                put("coral_kernel_code", cd.svm_precomputed(xs @ a @ xs.T, ys, xt @ a.T @ xs.T, cd.C_GRID_CORAL, cv_seed))
                if s == "D":
                    idx20 = cd.sample_source(ys_all, 20, rng)
                    xs20, ys20 = xs_all[idx20], ys_all[idx20]
                    a20 = cd.coral_matrix(xs20, color[t])
                    rec["n_train_d20"] = int(idx20.size)
                    put("na_linear_d20", cd.svm_features(xs20, ys20, xt, cd.C_GRID_NA, cv_seed))
                    put("coral_linear_d20", cd.svm_features(xs20 @ a20, ys20, xt, cd.C_GRID_CORAL, cv_seed))
                rows.write(json.dumps(rec) + "\n")
                rows.flush()
                integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                                          {"shift": rec["shift"], "trial": trial, "seconds": round(time.time() - started, 2)})
    return time.time() - started


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--trials", type=int, default=5)
    p.add_argument("--data-dir", default=os.path.join(PKG, "private/upstream/CORAL_Source_Code/CORAL_Source_Code/data"))
    a = p.parse_args()
    secs = run(a.out, a.trials, a.data_dir)
    print(json.dumps({"out": a.out, "trials_per_shift": a.trials, "seconds": round(secs, 1)}))


if __name__ == "__main__":
    main()
