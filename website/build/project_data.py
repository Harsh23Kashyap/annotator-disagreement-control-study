"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import glob
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
LEVELS = ["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def grid_label(value):
    # Spam rates print as in the protocol (0, 0.1, 0.25); divisiveness 1 prints as 1.0, as in the paper's axis.
    return "1.0" if value == 1 else ("0" if value == 0 else f"{value:g}")


def count(accuracy, denominator):
    exact = accuracy * denominator
    assert abs(exact - round(exact)) < 1e-6, f"{accuracy} x {denominator} is not a whole count"
    return round(exact)


def project_case(path):
    d = json.load(open(path))
    s = d["scores"]
    nut, pg = s["nutmeg"], s["per_group_mace"]
    paired = d["paired_nutmeg_vs_per_group_mace"]
    n, obs = d["n_items"], d["n_minority_observed"]
    unobs = n - obs
    assert paired["n_items"] == obs
    return {
        "id": os.path.basename(path).replace("_seed1.json", ""),
        "record": os.path.relpath(path, PKG),
        "record_sha256": sha256(path),
        "spam": grid_label(d["spam_rate"]),
        "div": grid_label(d["div_rate"]),
        "n_items": str(n),
        "observed": str(obs),
        "unobserved": str(unobs),
        "nutmeg_observed_right": str(count(nut["minority_accuracy_observed"], obs)),
        "per_group_observed_right": str(count(pg["minority_accuracy_observed"], obs)),
        "nutmeg_only_right": str(paired["a_right_only"]),
        "per_group_only_right": str(paired["b_right_only"]),
        "nutmeg_unobserved_labels": {lab: str(nut["unobserved_minority_label_counts"].get(lab, 0)) for lab in ("0", "1")},
        "per_group_unobserved_labels": {lab: str(pg["unobserved_minority_label_counts"].get(lab, 0)) for lab in ("0", "1")},
        "nutmeg_unobserved_right": str(count(nut["minority_accuracy_unobserved"], unobs)),
        "per_group_unobserved_right": str(count(pg["minority_accuracy_unobserved"], unobs)),
        "competence_r": f"{d['competence_corr']['nutmeg_vs_per_group_mace']:.3f}",
    }


def shown_values(case):
    out = []
    for key, value in case.items():
        if key in ("id", "record", "record_sha256"):
            continue
        out += list(value.values()) if isinstance(value, dict) else [value]
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    validated = set(json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["inputs"])
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    by_id = {c["id"]: c for c in claims}

    records = sorted(glob.glob(os.path.join(PKG, "results", "extension", "datasets", "*.json")))
    assert len(records) == 18, f"expected 18 dataset records, found {len(records)}"
    cases = []
    for path in records:
        assert os.path.relpath(path, PKG) in validated, f"{path} is not a validated input"
        case = project_case(path)
        missing = [v for v in shown_values(case) if v not in by_id["C19"]["display_values"]]
        assert not missing, f"{case['id']} shows values not in claim C19: {missing}"
        cases.append(case)
    cases.sort(key=lambda c: (float(c["spam"]), float(c["div"])))

    analysis = json.load(open(os.path.join(PKG, "results", "extension", "analysis.json")))
    by_div = analysis["secondary"]["by_divisiveness"]
    chart = {
        "levels": ["0" if lv == "0.0" else lv for lv in LEVELS],
        "datasets_per_level": str(by_div["0.0"]["n"]),
        "nutmeg": [f"{by_div[lv]['nutmeg_minority_all']:.3f}" for lv in LEVELS],
        "per_group": [f"{by_div[lv]['per_group_mace_minority_all']:.3f}" for lv in LEVELS],
    }
    assert all(by_div[lv]["n"] == 3 for lv in LEVELS)
    chart_values = chart["levels"] + chart["nutmeg"] + chart["per_group"] + [chart["datasets_per_level"]]
    missing = [v for v in chart_values if v not in by_id["C20"]["display_values"]]
    assert not missing, f"chart shows values not in claim C20: {missing}"

    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "cases": cases,
        "chart": chart,
        "default_case": "s0.1_d0.2",
        "compare_case": "s0.25_d0.2",
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
