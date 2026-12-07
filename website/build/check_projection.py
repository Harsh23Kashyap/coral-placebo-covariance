"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def resolve(doc, pointer):
    for key in pointer.strip("/").split("/"):
        doc = doc[key]
    return doc


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        for key in ("text", "display_values", "label", "evidence"):
            if src[key] != c[key]:
                problems.append(f"claim {c['id']} {key} differs from claims.json")
    for k in data["contrasts"]:
        path, pointer = k["source"].split("#")
        node = resolve(json.load(open(os.path.join(PKG, path))), pointer)
        got = (f"{node['estimate']:.2f}", f"{node['ci95'][0]:.2f}", f"{node['ci95'][1]:.2f}")
        if got != (k["estimate"], k["low"], k["high"]):
            problems.append(f"contrast {k['id']} differs from {k['source']}: {got}")
        shown = set()
        for cid in k["claim_ids"]:
            if cid not in claims:
                problems.append(f"contrast {k['id']} cites unknown claim {cid}")
            else:
                shown.update(claims[cid]["display_values"])
        for v in (k["estimate"], k["low"], k["high"]):
            if v not in shown:
                problems.append(f"contrast {k['id']} value {v} is not printed in its claims")
    summary_path = os.path.join(PKG, "results", "extension-run-1", "summary.json")
    if data["summary_sha256"] != hashlib.sha256(open(summary_path, "rb").read()).hexdigest():
        problems.append("summary.json hash changed")
    if data["decision"] != json.load(open(summary_path))["decision"]:
        problems.append("decision differs from summary.json")
    if data["margin"] not in claims["C2"]["display_values"]:
        problems.append("margin is not printed in C2")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
