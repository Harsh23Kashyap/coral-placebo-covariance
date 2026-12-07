"""Write public/data.json from validated results only. Fails if a validation did not pass, its input hash changed,
the rerun did not match, or a contrast rounded from summary.json differs from the value printed in claims.json."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SUMMARY = "results/extension-run-1/summary.json"

# Each contrast: where summary.json holds it, and the claim whose display_values print it.
CONTRASTS = [
    {"id": "target-vs-wrong", "pointer": ["primary"], "claim": "C1", "claim_ids": ["C1", "C2", "C3", "C4"],
     "arms": ["coral", "placebo"], "short": "Target against wrong-domain covariance", "name": "CORAL with the target covariance against CORAL with a wrong domain's covariance",
     "basis": "240 trials on 12 shifts", "label": "clean rerun"},
    {"id": "target-vs-wrong-without-close", "pointer": ["secondary", "primary_without_close_shifts"], "claim": "C10", "claim_ids": ["C10"],
     "arms": ["coral", "placebo"], "short": "The same, without D->A and D->C", "name": "The same contrast without D->A and D->C, where the wrong-domain covariance came close to the target",
     "basis": "the same run, D->A and D->C left out", "label": "authored diagnostic"},
    {"id": "coral-vs-none", "pointer": ["secondary", "coral_minus_na"], "claim": "C5", "claim_ids": ["C5", "C6"],
     "arms": ["coral", "none"], "short": "CORAL against no adaptation", "name": "CORAL with the target covariance against no adaptation",
     "basis": "240 trials on 12 shifts", "label": "clean rerun"},
    {"id": "wrong-vs-none", "pointer": ["secondary", "placebo_minus_na"], "claim": "C5", "claim_ids": ["C5"],
     "arms": ["placebo", "none"], "short": "Wrong-domain covariance against no adaptation", "name": "CORAL with a wrong domain's covariance against no adaptation",
     "basis": "240 trials on 12 shifts", "label": "clean rerun"},
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def two(x):
    return f"{x:.2f}"


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    assert json.load(open(os.path.join(PKG, "results", "rerun.json")))["matched"] is True, "clean rerun did not match"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    by_id = {c["id"]: c for c in claims}
    summary = json.load(open(os.path.join(PKG, SUMMARY)))
    contrasts = []
    for spec in CONTRASTS:
        node = summary
        for key in spec["pointer"]:
            node = node[key]
        est, low, high = two(node["estimate"]), two(node["ci95"][0]), two(node["ci95"][1])
        shown = by_id[spec["claim"]]["display_values"]
        for v in (est, low, high):
            assert v in shown, f"{spec['id']}: {v} from {SUMMARY} is not printed in claim {spec['claim']}"
        contrasts.append({"id": spec["id"], "name": spec["name"], "short": spec["short"], "arms": spec["arms"], "basis": spec["basis"], "label": spec["label"],
                          "estimate": est, "low": low, "high": high, "claim_ids": spec["claim_ids"],
                          "source": SUMMARY + "#/" + "/".join(spec["pointer"])})
    margin = "1.0"
    assert margin in by_id["C2"]["display_values"], "margin not printed in C2"
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values", "label", "evidence")} for c in claims],
            "contrasts": contrasts, "margin": margin, "decision": summary["decision"], "summary_sha256": sha256(os.path.join(PKG, SUMMARY))}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
