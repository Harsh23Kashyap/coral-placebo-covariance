"""Compare the clean rerun with the sealed run by the PROTOCOL.md "Rerun tolerance" rules and write results/rerun.json.

Rules: every per-trial accuracy should match exactly; tolerance is the primary estimate within 0.05 points and an
identical decision, and if per-trial accuracies differ, at most 1 of 240 trials may differ by more than one test image
in any arm. Timings are excluded. Standard library only; nothing from src/ or scripts/ is imported.

The development-slice baseline (results/baseline-dev, NA, CORAL and the code variants) has no rerun rule in
PROTOCOL.md, so the same per-trial rules are applied to it: exact expected; tolerance each arm's 12-shift mean
within 0.05 points and at most 1 of its 60 trials off by more than one test image in any arm.

Usage: python3 -B validate/compare_rerun.py --rerun results/rerun-1 [--baseline-rerun results/rerun-1-baseline-dev]
       --command "<the exact rerun command>"
"""
import argparse
import hashlib
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGINAL = "results/extension-run-1"
BASELINE = "results/baseline-dev"
PRIMARY_TOL = 0.05
MAX_TRIALS_OVER_ONE_IMAGE = 1
TIMING_FIELDS = {"seconds"}
TARGET_SIZE = {"A": 958, "C": 1123, "D": 157, "W": 295}


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def arm_accuracies(r):
    acc = {"na_linear": r["na_linear"], "coral_linear": r["coral_linear"], "placebo_mean": r["placebo_mean"]}
    acc.update({f"placebo.{p}.acc": v["acc"] for p, v in r["placebo"].items()})
    return acc


def flat(obj, prefix=""):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            out.update(flat(v, f"{prefix}{k}."))
        return out
    if isinstance(obj, list):
        out = {}
        for i, v in enumerate(obj):
            out.update(flat(v, f"{prefix}{i}."))
        return out
    return {prefix.rstrip("."): obj}


def warning_lines(rel):
    path = os.path.join(PKG, rel)
    if not os.path.exists(path):
        return None
    with open(path, errors="replace") as f:
        return sum("RuntimeWarning" in line for line in f)


def shift_mean(rows, arm):
    by_shift = {}
    for r in rows:
        if arm in r["arms"]:
            by_shift.setdefault(r["shift"], []).append(r["arms"][arm]["acc"])
    return sum(sum(v) / len(v) for v in by_shift.values()) / len(by_shift)


def compare_baseline(rerun_dir):
    orig = read_jsonl(os.path.join(PKG, BASELINE, "trials.jsonl"))
    new = read_jsonl(os.path.join(PKG, rerun_dir, "trials.jsonl"))
    differences, field_diffs, over_one_image = [], 0, 0
    same_rows = [(r["shift"], r["trial"]) for r in orig] == [(r["shift"], r["trial"]) for r in new]
    if not same_rows:
        differences.append({"field": "baseline trials.jsonl (shift, trial) list", "detail": f"{len(orig)} vs {len(new)} rows"})
    for o, n in zip(orig, new):
        fo, fn = flat(o), flat(n)
        for k in sorted(set(fo) | set(fn)):
            if fo.get(k) != fn.get(k):
                field_diffs += 1
                if len(differences) < 20:
                    differences.append({"field": f"baseline trials.jsonl[{o['shift']} {o['trial']}].{k}",
                                        "original": fo.get(k), "rerun": fn.get(k)})
        one_image = 100.0 / TARGET_SIZE[o["shift"][-1]]
        if any(abs(v["acc"] - n["arms"].get(a, {}).get("acc", float("inf"))) > one_image + 1e-9
               for a, v in o["arms"].items()):
            over_one_image += 1
    arms = sorted({a for r in orig for a in r["arms"]})
    means = {a: [shift_mean(orig, a), shift_mean(new, a)] for a in arms} if same_rows else {}
    mean_gap = max((abs(x - y) for x, y in means.values()), default=float("inf"))
    exact = same_rows and field_diffs == 0
    return {"original": f"{BASELINE}/trials.jsonl", "rerun": f"{rerun_dir}/trials.jsonl",
            "inputs": {f"{BASELINE}/trials.jsonl": sha256(os.path.join(PKG, BASELINE, "trials.jsonl")),
                       f"{rerun_dir}/trials.jsonl": sha256(os.path.join(PKG, rerun_dir, "trials.jsonl"))},
            "rows": [len(orig), len(new)], "arms": arms, "all_compared_fields_identical": exact,
            "differing_trial_fields": field_diffs, "trials_over_one_test_image": over_one_image,
            "twelve_shift_means": means, "largest_mean_gap": mean_gap,
            "matched": same_rows and mean_gap <= PRIMARY_TOL and over_one_image <= MAX_TRIALS_OVER_ONE_IMAGE,
            "differences": differences}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rerun", required=True)
    ap.add_argument("--baseline-rerun")
    ap.add_argument("--command", action="append", required=True)
    ap.add_argument("--out", default="results/rerun.json")
    a = ap.parse_args()
    orig_rows = read_jsonl(os.path.join(PKG, ORIGINAL, "trials.jsonl"))
    new_rows = read_jsonl(os.path.join(PKG, a.rerun, "trials.jsonl"))
    with open(os.path.join(PKG, ORIGINAL, "summary.json")) as f:
        orig_sum = json.load(f)
    with open(os.path.join(PKG, a.rerun, "summary.json")) as f:
        new_sum = json.load(f)

    differences = []
    if [(r["shift"], r["trial"]) for r in orig_rows] != [(r["shift"], r["trial"]) for r in new_rows]:
        differences.append({"field": "trials.jsonl (shift, trial) list", "detail": f"{len(orig_rows)} vs {len(new_rows)} rows"})
    field_diffs, over_one_image, acc_diffs = 0, 0, 0
    for o, n in zip(orig_rows, new_rows):
        fo, fn = flat(o), flat(n)
        for k in sorted(set(fo) | set(fn)):
            if fo.get(k) != fn.get(k):
                field_diffs += 1
                if len(differences) < 20:
                    differences.append({"field": f"trials.jsonl[{o['shift']} {o['trial']}].{k}", "original": fo.get(k), "rerun": fn.get(k)})
        ao, an = arm_accuracies(o), arm_accuracies(n)
        if ao != an:
            acc_diffs += 1
            one_image = 100.0 / o["n_test"]
            if any(abs(ao[k] - an.get(k, float("inf"))) > one_image + 1e-9 for k in ao):
                over_one_image += 1
    fo, fn = flat(orig_sum), flat(new_sum)
    summary_diffs = [k for k in sorted(set(fo) | set(fn)) if k.split(".")[-1] not in TIMING_FIELDS and fo.get(k) != fn.get(k)]
    differences += [{"field": f"summary.json.{k}", "original": fo.get(k), "rerun": fn.get(k)} for k in summary_diffs[:20]]

    primary_gap = abs(orig_sum["primary"]["estimate"] - new_sum["primary"]["estimate"])
    same_decision = orig_sum["decision"] == new_sum["decision"]
    exact = field_diffs == 0 and not summary_diffs and len(orig_rows) == len(new_rows)
    matched = (len(orig_rows) == len(new_rows) and primary_gap <= PRIMARY_TOL and same_decision
               and over_one_image <= MAX_TRIALS_OVER_ONE_IMAGE)
    extension_matched = matched
    baseline = compare_baseline(a.baseline_rerun) if a.baseline_rerun else None
    log_paths = [ORIGINAL + ".log", a.rerun.rstrip("/") + ".log"]
    if baseline is not None:
        log_paths += [BASELINE + ".log", a.baseline_rerun.rstrip("/") + ".log"]
    if baseline is not None:
        matched = matched and baseline["matched"]
        differences += baseline["differences"]
    record = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from environment/uv.lock, no rebuild); "
                       "python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty never-created "
                       "directory so no existing __pycache__ was read; SSH_AUTH_SOCK and CLAUDE_CODE_MESSAGING_TOKEN unset",
        "commands": a.command,
        "inputs": {f"{ORIGINAL}/trials.jsonl": sha256(os.path.join(PKG, ORIGINAL, "trials.jsonl")),
                   f"{a.rerun}/trials.jsonl": sha256(os.path.join(PKG, a.rerun, "trials.jsonl")),
                   f"{ORIGINAL}/summary.json": sha256(os.path.join(PKG, ORIGINAL, "summary.json")),
                   f"{a.rerun}/summary.json": sha256(os.path.join(PKG, a.rerun, "summary.json"))},
        "compared": ["trials.jsonl: every field of every row (NA, CORAL and both placebo arms: accuracy, chosen C, "
                     "n_train, n_test, n_cov, residuals, discordant counts, placebo_mean)",
                     "summary.json: every field except seconds"]
                    + ([f"{BASELINE}/trials.jsonl: every field of every row (all 4 arms plus the 2 DSLR 20-per-class "
                        "arms: accuracy, chosen C, cross-validation accuracy, n_train)"] if baseline else []),
        "excluded_fields": ["summary.json seconds", "progress.jsonl seconds", "receipt seconds",
                            "run logs (numpy matmul RuntimeWarning lines on stderr; counted, not compared)"],
        "log_runtime_warning_lines": {p: warning_lines(p) for p in log_paths},
        "tolerances": {"primary_estimate_points": PRIMARY_TOL, "decision": "identical",
                       "trials_over_one_test_image_in_any_arm": MAX_TRIALS_OVER_ONE_IMAGE,
                       "baseline_dev_twelve_shift_mean_points": PRIMARY_TOL},
        "result": {"rows": [len(orig_rows), len(new_rows)], "all_compared_fields_identical": exact,
                   "trials_jsonl_byte_identical": sha256(os.path.join(PKG, ORIGINAL, "trials.jsonl"))
                   == sha256(os.path.join(PKG, a.rerun, "trials.jsonl")),
                   "differing_trial_fields": field_diffs, "trials_with_any_accuracy_change": acc_diffs,
                   "trials_over_one_test_image": over_one_image, "primary_estimate_gap": primary_gap,
                   "decision": [orig_sum["decision"], new_sum["decision"]], "matched": extension_matched},
        "baseline_dev": baseline,
        "matched": matched,
        "differences": differences,
    }
    with open(os.path.join(PKG, a.out), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"matched": matched, "exact": exact, "primary_gap": primary_gap, "field_diffs": field_diffs,
                      "baseline_matched": None if baseline is None else baseline["matched"],
                      "baseline_exact": None if baseline is None else baseline["all_compared_fields_identical"]}))


if __name__ == "__main__":
    main()
