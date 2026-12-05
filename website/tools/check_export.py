"""Check a case-explorer export against the site's data.json and, inside the package, the dataset records.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the export's hash, claim ids and every case field match; exit 1 with the reasons otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PKG = os.path.dirname(SITE)
sys.path.insert(0, os.path.join(SITE, "build"))


def load_site_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path)), rel
    sys.exit("FAIL no data.json in website/dist or website/public")


def main(path):
    export = json.load(open(path))
    data, data_rel = load_site_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append(f"{data_rel} does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if export.get(key) != data.get(key):
            problems.append(f"{key} is {export.get(key)!r}, the site data has {data.get(key)!r}")
    claim_ids = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= claim_ids:
        problems.append(f"claim ids {export.get('claim_ids')} are missing or not in the site's claims")
    cases = {c["id"]: c for c in data["cases"]}
    exported = export.get("cases") or []
    if len(exported) != 2:
        problems.append(f"expected 2 cases, found {len(exported)}")
    records_here = os.path.isdir(os.path.join(PKG, "results", "extension", "datasets"))
    if records_here:
        from project_data import project_case, sha256
    for case in exported:
        ref = cases.get(case.get("id"))
        if ref is None:
            problems.append(f"case {case.get('id')!r} is not one of the 18 datasets")
            continue
        if case != ref:
            problems.append(f"case {case['id']} differs from {data_rel}")
        if records_here:
            record = os.path.join(PKG, ref["record"])
            if sha256(record) != ref["record_sha256"]:
                problems.append(f"case {case['id']}: record hash changed since the site was built")
            elif project_case(record) != case:
                problems.append(f"case {case['id']}: counts differ from {ref['record']}")
    for p in problems:
        print("FAIL", p)
    checked = "site data and dataset records" if records_here else "site data"
    print("export check", "FAIL" if problems else f"PASS ({len(exported)} cases checked against the {checked})")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
