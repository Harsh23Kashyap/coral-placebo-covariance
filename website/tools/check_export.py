"""Check a comparison exported from the page against the built data.json and claims.json.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the export's provenance and every copied value match; exit 1 with the reasons otherwise.
"""
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip())
        sys.exit(2)
    exp = json.load(open(sys.argv[1]))
    data = json.load(open(os.path.join(SITE, "dist", "data.json")))
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    contrasts = {k["id"]: k for k in data["contrasts"]}
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs from data.json")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from data.json")
    ids = exp.get("claim_ids") or []
    if not ids or any(c not in claims for c in ids):
        problems.append(f"claim_ids missing or unknown: {ids}")
    comp = exp.get("comparison") or {}
    if comp.get("margin") != data["margin"]:
        problems.append("margin differs from data.json")
    picked = [comp.get("a"), comp.get("b")]
    if any(not isinstance(p, dict) for p in picked):
        problems.append("comparison needs contrasts a and b")
    else:
        for side, p in zip("ab", picked):
            ref = contrasts.get(p.get("id"))
            if not ref:
                problems.append(f"contrast {side}: unknown id {p.get('id')}")
                continue
            for key in ("estimate", "low", "high", "label", "source", "claim_ids"):
                if p.get(key) != ref[key]:
                    problems.append(f"contrast {side}: {key} differs from data.json")
            if not set(ref["claim_ids"]) <= set(ids):
                problems.append(f"contrast {side}: its claims are not all listed in claim_ids")
            inside = float(ref["low"]) > -float(data["margin"]) and float(ref["high"]) < float(data["margin"])
            if p.get("interval_inside_margin") is not inside:
                problems.append(f"contrast {side}: interval_inside_margin should be {inside}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
