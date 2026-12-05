"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import LEVELS, project_case  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c.get(k) for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("data.json does not carry every claim")

    for case in data["cases"]:
        path = os.path.join(PKG, case["record"])
        if not os.path.exists(path):
            problems.append(f"case {case['id']}: record {case['record']} missing")
            continue
        if project_case(path) != case:
            problems.append(f"case {case['id']} differs from its dataset record")
    if len(data["cases"]) != 18:
        problems.append(f"expected 18 cases, found {len(data['cases'])}")

    by_div = json.load(open(os.path.join(PKG, "results", "extension", "analysis.json")))["secondary"]["by_divisiveness"]
    chart = data["chart"]
    for i, lv in enumerate(LEVELS):
        if chart["nutmeg"][i] != f"{by_div[lv]['nutmeg_minority_all']:.3f}" or chart["per_group"][i] != f"{by_div[lv]['per_group_mace_minority_all']:.3f}":
            problems.append(f"chart value at divisiveness {lv} differs from analysis.json")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
