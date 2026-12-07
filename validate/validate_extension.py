"""Separate validator for the sealed placebo-covariance run.

Recomputes the primary endpoint, the decision and every count in summary.json from trials.jsonl alone, using the
rules written in PROTOCOL.md and the paper's metric (accuracy = percent of target images classified correctly).
Standard library only; it imports nothing from src/ or scripts/. Each corruption test edits a copy of the raw rows
and must make validation fail.

Usage: python3 -B validate/validate_extension.py [--run results/extension-run-1] [--out results/extension-validation.json]
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import re
import statistics

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SHIFTS = ["A->C", "A->D", "A->W", "C->A", "C->D", "C->W", "D->A", "D->C", "D->W", "W->A", "W->C", "W->D"]
DOMAIN_SIZE = {"A": 958, "C": 1123, "D": 157, "W": 295}
PER_CLASS = {"A": 20, "C": 20, "D": 8, "W": 20}
CLASSES = 10
TRIALS = 20
COHORT_SEED = 157900
C_GRID_NA = {0.001, 0.01, 0.1, 1, 10, 100}
C_GRID_CORAL = {0.001, 0.01, 0.1, 1, 10, 100, 1000, 10000}
# PROTOCOL.md: "normal 95 percent interval (z 1.96)". z is given to 3 significant digits, so interval bounds are
# compared at CI_TOL while estimates, standard errors and shift means are compared at TOL.
Z = 1.96
CI_TOL = 1e-4
MARGIN = 1.0
FLOOR_HALF_WIDTH = 0.5
FLOOR_DISCORDANT = 200
CLOSE_RESIDUAL = 0.5
TOL = 1e-9

# Counts stated in CONTINUATION.md (stage 9) as an authored diagnostic read from trials.jsonl; summary.json lacks them.
NOTES = {"coral_above_placebo_trials": 159, "ties": 2, "close_pairs": 40,
         "arm_means": {"na": 43.32, "placebo": 44.35, "coral": 45.09},
         "c_counts": {"na": {0.001: 28, 0.01: 212}, "coral": {0.001: 18, 0.01: 222}, "placebo": {0.001: 56, 0.01: 424}}}

DATA_DIR = "private/upstream/CORAL_Source_Code/CORAL_Source_Code/data"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def stratified(groups, z=Z):
    """PROTOCOL.md estimator: mean of shift means; se = sqrt(sum var_s / n_s) / k with ddof 1; normal 95 percent CI."""
    means = {s: statistics.fmean(v) for s, v in groups.items()}
    k = len(groups)
    est = sum(means.values()) / k
    se = math.sqrt(sum(statistics.variance(v) / len(v) for v in groups.values())) / k
    return {"estimate": est, "se": se, "ci95": [est - z * se, est + z * se], "z": z, "per_shift_mean": means,
            "shifts_positive": sum(1 for m in means.values() if m > 0), "shifts": k}


def decide(est, discordant):
    lo, hi = est["ci95"]
    if discordant < FLOOR_DISCORDANT:
        return "no contrast"
    if est["z"] * est["se"] > FLOOR_HALF_WIDTH:
        return "inconclusive: CI wider than the precision floor"
    if est["estimate"] >= MARGIN and lo > 0:
        return "target-specific gain"
    if est["estimate"] <= -MARGIN and hi < 0:
        return "placebo better"
    if lo > -MARGIN and hi < MARGIN:
        return "tie: no target-specific gain"
    return "inconclusive"


def close(a, b, tol=TOL):
    return abs(a - b) <= tol


def same_estimate(mine, theirs):
    if set(mine["per_shift_mean"]) != set(theirs.get("per_shift_mean", {})):
        return False
    return (close(mine["estimate"], theirs["estimate"]) and close(mine["se"], theirs["se"])
            and all(close(x, y, CI_TOL) for x, y in zip(mine["ci95"], theirs["ci95"]))
            and all(close(mine["per_shift_mean"][s], theirs["per_shift_mean"][s]) for s in mine["per_shift_mean"])
            and mine["shifts_positive"] == theirs["shifts_positive"] and mine["shifts"] == theirs["shifts"])


def correct_count(acc, n):
    k = acc * n / 100.0
    return round(k), abs(k - round(k)) < 1e-6


def row_problems(r):
    """Identities a single trial row must satisfy under PROTOCOL.md."""
    out = []
    s, t = r["shift"].split("->")
    n = r["n_test"]
    if n != DOMAIN_SIZE[t]:
        out.append(f"n_test {n} is not the {t} size {DOMAIN_SIZE[t]}")
    if r["n_train"] != PER_CLASS[s] * CLASSES:
        out.append(f"n_train {r['n_train']} is not {PER_CLASS[s]} per class x {CLASSES}")
    if r["na_C"] not in C_GRID_NA or r["coral_C"] not in C_GRID_CORAL:
        out.append("chosen C outside its grid")
    if not abs(r["coral_residual"]) < 1e-10:
        out.append(f"CORAL residual {r['coral_residual']} is not 0")
    k_co, ok_co = correct_count(r["coral_linear"], n)
    _, ok_na = correct_count(r["na_linear"], n)
    if not (ok_co and ok_na):
        out.append("NA or CORAL accuracy is not a whole number of test images")
    placebo_domains = sorted(d for d in DOMAIN_SIZE if d not in (s, t))
    if sorted(r["placebo"]) != placebo_domains:
        out.append(f"placebo domains {sorted(r['placebo'])} are not {placebo_domains}")
        return out
    for p, v in r["placebo"].items():
        k_p, ok_p = correct_count(v["acc"], n)
        if not ok_p:
            out.append(f"placebo {p} accuracy is not a whole number of test images")
        if v["C"] not in C_GRID_CORAL:
            out.append(f"placebo {p} C outside the grid")
        if v["n_cov"] != min(DOMAIN_SIZE[t], DOMAIN_SIZE[p]):
            out.append(f"placebo {p} n_cov {v['n_cov']} is not min(n_target, n_P)")
        if v["coral_only_right"] - v["placebo_only_right"] != k_co - k_p:
            out.append(f"placebo {p} discordant counts disagree with the accuracies")
        if v["coral_only_right"] > k_co or v["placebo_only_right"] > k_p or v["coral_only_right"] + v["placebo_only_right"] > n:
            out.append(f"placebo {p} discordant counts exceed the correct counts")
    if not close(r["placebo_mean"], statistics.fmean(v["acc"] for v in r["placebo"].values())):
        out.append("placebo_mean is not the mean of the 2 placebo accuracies")
    return out


def recompute(rows):
    diffs, gaps, pna = {}, {}, {}
    for r in rows:
        diffs.setdefault(r["shift"], []).append(r["coral_linear"] - r["placebo_mean"])
        gaps.setdefault(r["shift"], []).append(r["coral_linear"] - r["na_linear"])
        pna.setdefault(r["shift"], []).append(r["placebo_mean"] - r["na_linear"])
    discordant = sum(v["coral_only_right"] + v["placebo_only_right"] for r in rows for v in r["placebo"].values())
    primary = stratified(diffs)
    close_shifts = sorted({r["shift"] for r in rows for v in r["placebo"].values() if v["residual"] < CLOSE_RESIDUAL})
    rest = {k: v for k, v in diffs.items() if k not in close_shifts}
    return {"primary": primary, "discordant_predictions": discordant, "decision": decide(primary, discordant),
            "coral_minus_na": stratified(gaps), "placebo_minus_na": stratified(pna),
            "close_shifts": close_shifts, "primary_without_close_shifts": stratified(rest) if rest and close_shifts else None}


def notes_counts(rows):
    d = [r["coral_linear"] - r["placebo_mean"] for r in rows]
    pairs = [v for r in rows for v in r["placebo"].values()]
    tally = {"na": {}, "coral": {}, "placebo": {}}
    for r in rows:
        tally["na"][r["na_C"]] = tally["na"].get(r["na_C"], 0) + 1
        tally["coral"][r["coral_C"]] = tally["coral"].get(r["coral_C"], 0) + 1
        for v in r["placebo"].values():
            tally["placebo"][v["C"]] = tally["placebo"].get(v["C"], 0) + 1
    return {"coral_above_placebo_trials": sum(1 for x in d if x > 0), "ties": sum(1 for x in d if x == 0),
            "close_pairs": sum(1 for v in pairs if v["residual"] < CLOSE_RESIDUAL),
            "arm_means": {"na": statistics.fmean(r["na_linear"] for r in rows),
                          "placebo": statistics.fmean(r["placebo_mean"] for r in rows),
                          "coral": statistics.fmean(r["coral_linear"] for r in rows)},
            "c_counts": tally}


def validate(rows, summary, progress):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    keys = [(r["shift"], r["trial"]) for r in rows]
    expected = [(s, i) for s in SHIFTS for i in range(TRIALS)]
    check("membership: 12 shifts x 20 trials, protocol order, no duplicates", keys == expected,
          f"{len(rows)} rows, {len(set(keys))} distinct (shift, trial) pairs")
    check("progress.jsonl lists the same trials in the same order",
          [(p["shift"], p["trial"]) for p in progress] == keys, f"{len(progress)} progress rows")
    seconds = [p["seconds"] for p in progress]
    check("progress timestamps never decrease", all(a <= b for a, b in zip(seconds, seconds[1:])))
    problems = [f"{r['shift']} trial {r['trial']}: {m}" for r in rows if r["shift"] in SHIFTS for m in row_problems(r)]
    check("per-trial identities (sizes, splits, grids, whole-image accuracies, discordant arithmetic, placebo mean)",
          not problems, "; ".join(problems[:5]) or f"{len(rows)} rows clean")
    if any(r["shift"] not in SHIFTS for r in rows):
        check("shift labels are protocol shifts", False, "unknown shift label")
        return checks, None

    mine = recompute(rows)
    sec = summary["secondary"]
    check("primary endpoint matches summary.json", same_estimate(mine["primary"], summary["primary"]),
          f"recomputed {mine['primary']['estimate']:.6f}, reported {summary['primary']['estimate']:.6f}")
    rp = summary["primary"]
    implied = (rp["ci95"][1] - rp["ci95"][0]) / (2 * rp["se"])
    gap = max(abs(x - y) for x, y in zip(mine["primary"]["ci95"], rp["ci95"]))
    check("reported interval uses a z that rounds to the protocol's 1.96", round(implied, 2) == Z,
          f"reported bounds imply z {implied:.6f}; with z 1.96 the bounds differ by {gap:.2e} points")
    check("discordant predictions match", mine["discordant_predictions"] == summary["discordant_predictions"],
          f"recomputed {mine['discordant_predictions']}, reported {summary['discordant_predictions']}")
    check("decision follows the protocol rules", mine["decision"] == summary["decision"],
          f"recomputed '{mine['decision']}', reported '{summary['decision']}'")
    check("CORAL minus NA matches", same_estimate(mine["coral_minus_na"], sec["coral_minus_na"]))
    check("placebo minus NA matches", same_estimate(mine["placebo_minus_na"], sec["placebo_minus_na"]))
    check("shifts with a placebo residual under 0.5 match",
          mine["close_shifts"] == sec["shifts_with_placebo_residual_below_0.5"], ", ".join(mine["close_shifts"]))
    reported_rest = sec.get("primary_without_close_shifts")
    ok_rest = (mine["primary_without_close_shifts"] is None and reported_rest is None) or (
        mine["primary_without_close_shifts"] is not None and reported_rest is not None
        and same_estimate(mine["primary_without_close_shifts"], reported_rest))
    check("primary without the close shifts matches", ok_rest)
    check("cohort size and seed fields", summary.get("trials_per_shift") == TRIALS and summary.get("cohort_seed") == COHORT_SEED)

    n = notes_counts(rows)
    ok_notes = (n["coral_above_placebo_trials"] == NOTES["coral_above_placebo_trials"] and n["ties"] == NOTES["ties"]
                and n["close_pairs"] == NOTES["close_pairs"]
                and all(round(n["arm_means"][a], 2) == NOTES["arm_means"][a] for a in NOTES["arm_means"])
                and all(n["c_counts"][a].get(c, 0) == k for a in NOTES["c_counts"] for c, k in NOTES["c_counts"][a].items()))
    check("stage-9 diagnostic counts in CONTINUATION.md", ok_notes,
          f"CORAL above placebo {n['coral_above_placebo_trials']}/240, ties {n['ties']}, residual under 0.5 "
          f"{n['close_pairs']}/480, means NA {n['arm_means']['na']:.2f} placebo {n['arm_means']['placebo']:.2f} "
          f"CORAL {n['arm_means']['coral']:.2f}")
    return checks, {"mine": mine, "notes": n}


def corruptions(rows, summary):
    """Each returns (rows, summary) copies with one planted fault."""
    def reorder(r, s):
        r[0], r[1] = r[1], r[0]
        return r, s

    def score_change(r, s):
        r[30]["coral_linear"] += 100.0 / r[30]["n_test"]
        return r, s

    def dropped_shift(r, s):
        return [x for x in r if x["shift"] != "W->D"], s

    def membership_swap(r, s):
        r[45] = copy.deepcopy(r[44])
        return r, s

    def swapped_arms(r, s):
        for x in r:
            if x["shift"] == "D->W":
                x["coral_linear"], x["placebo_mean"] = x["placebo_mean"], x["coral_linear"]
        return r, s

    def shift_label_flip(r, s):
        r[50]["shift"] = "C->W"
        return r, s

    def decision_label_flip(r, s):
        s["decision"] = "target-specific gain"
        return r, s

    def placebo_domain_flip(r, s):
        x = r[100]
        x["placebo"] = {("A" if k == "C" else "C" if k == "A" else k): v for k, v in x["placebo"].items()}
        return r, s

    return {"reorder two trials (swap rows 0 and 1)": reorder,
            "score change: one CORAL accuracy up by one test image": score_change,
            "membership: drop shift W->D": dropped_shift,
            "membership: trial row 45 replaced by a copy of row 44": membership_swap,
            "label flip: CORAL and placebo arms swapped on D->W": swapped_arms,
            "label flip: one A->W row relabelled C->W": shift_label_flip,
            "label flip: decision rewritten to target-specific gain": decision_label_flip,
            "label flip: placebo domain keys swapped on one row": placebo_domain_flip}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results/extension-run-1")
    ap.add_argument("--out", default="results/extension-validation.json")
    ap.add_argument("--dry-run", action="store_true", help="print the record instead of writing it")
    a = ap.parse_args()
    run = os.path.join(PKG, a.run)
    paths = {k: os.path.join(run, k) for k in ("trials.jsonl", "summary.json", "progress.jsonl")}
    rows, progress = read_jsonl(paths["trials.jsonl"]), read_jsonl(paths["progress.jsonl"])
    with open(paths["summary.json"]) as f:
        summary = json.load(f)
    inputs = {os.path.relpath(p, PKG): sha256(p) for p in paths.values()}
    inputs["PROTOCOL.md"] = sha256(os.path.join(PKG, "PROTOCOL.md"))

    checks, rec = validate(rows, summary, progress)

    with open(os.path.join(PKG, "results/freeze.json")) as f:
        seal = json.load(f)["files"]
    bad = [rel for rel, digest in seal.items() if sha256(os.path.join(PKG, rel)) != digest]
    checks.append({"name": "sealed files unchanged (sha256 against results/freeze.json)", "ok": not bad,
                   "detail": ", ".join(bad) or f"{len(seal)} files match"})
    with open(os.path.join(PKG, "FEASIBILITY.md")) as f:
        listed = dict(re.findall(r"\|\s*data/(\S+\.mat)\s*\|\s*([0-9a-f]{64})\s*\|", f.read()))
    data_bad = [n for n, d in listed.items() if sha256(os.path.join(PKG, DATA_DIR, n)) != d]
    checks.append({"name": "SURF data files match FEASIBILITY.md sha256", "ok": len(listed) == 4 and not data_bad,
                   "detail": f"{len(listed) - len(data_bad)} of {len(listed)} match"})
    receipt_path = os.path.join(PKG, a.run.rstrip("/") + "-receipt.json.gz")
    if os.path.exists(receipt_path):
        with gzip.open(receipt_path) as f:
            receipt = json.load(f)
        printed = json.loads(receipt["stdout"].strip().splitlines()[-1])
        ok = (receipt["returncode"] == 0 and not receipt["timed_out"] and printed["decision"] == summary["decision"]
              and close(printed["estimate"], summary["primary"]["estimate"]))
        checks.append({"name": "receipt: exit 0, not timed out, printed result equals summary.json", "ok": ok,
                       "detail": f"returncode {receipt['returncode']}, {receipt['seconds']} s"})
        inputs[os.path.relpath(receipt_path, PKG)] = sha256(receipt_path)

    tests = []
    for name, fn in corruptions(rows, summary).items():
        bad_rows, bad_summary = fn(copy.deepcopy(rows), copy.deepcopy(summary))
        try:
            got, _ = validate(bad_rows, bad_summary, progress)
            failed = [c["name"] for c in got if not c["ok"]]
        except (KeyError, ValueError, TypeError, statistics.StatisticsError) as exc:
            failed = [f"raised {type(exc).__name__}: {exc}"]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})

    mine = rec["mine"] if rec else None
    out = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": inputs, "passed": all(c["ok"] for c in checks), "checks": checks, "corruption_tests": tests,
           "recomputed": None if mine is None else {
               "primary_endpoint": mine["primary"]["estimate"], "se": mine["primary"]["se"],
               "ci95": mine["primary"]["ci95"], "decision": mine["decision"],
               "discordant_predictions": mine["discordant_predictions"],
               "shifts_positive": mine["primary"]["shifts_positive"],
               "coral_minus_na": mine["coral_minus_na"]["estimate"],
               "placebo_minus_na": mine["placebo_minus_na"]["estimate"],
               "close_shifts": mine["close_shifts"],
               "primary_without_close_shifts": (mine["primary_without_close_shifts"] or {}).get("estimate"),
               "diagnostic_counts": rec["notes"]}}
    if a.dry_run:
        print(json.dumps(out, indent=1, default=str))
    else:
        with open(os.path.join(PKG, a.out), "x") as f:
            json.dump(out, f, indent=1, default=str)
            f.write("\n")
    print(json.dumps({"passed": out["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests)}))


if __name__ == "__main__":
    main()
