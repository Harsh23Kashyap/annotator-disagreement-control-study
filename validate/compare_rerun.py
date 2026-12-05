"""Compare the clean rerun (results/rerun-clean) with the sealed run (results/extension); write results/rerun.json.

Rule from PROTOCOL.md (Rerun tolerance): same seed, lockfile and machine, so per-dataset accuracies must be
identical; any difference is a finding about determinism. Every field of every dataset record is compared
for exact equality except wall-clock timings. The rerun's analysis.json, written by the analysis script
into the rerun directory, is compared field by field with the sealed run's analysis.json. The primary
endpoint is also recomputed for both runs by validate/validate_extension.py's own functions.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402  (this stage's own validator, not producer code)

FIRST = os.path.join("results", "extension")
RERUN = os.path.join("results", "rerun-clean")
EXCLUDED = ("timings", "restart_check.seconds")


def flatten(x, prefix=""):
    if isinstance(x, dict):
        out = {}
        for k, val in x.items():
            out.update(flatten(val, f"{prefix}.{k}" if prefix else k))
        return out
    if isinstance(x, list):
        out = {}
        for i, val in enumerate(x):
            out.update(flatten(val, f"{prefix}[{i}]"))
        return out
    return {prefix: x}


def excluded(path):
    return any(path == e or path.startswith(e + ".") for e in EXCLUDED)


def main():
    os.chdir(v.PKG)
    a, b = v.load(FIRST), v.load(RERUN)
    diffs, compared = [], set()
    names_a, names_b = sorted(a["datasets"]), sorted(b["datasets"])
    if names_a != names_b:
        diffs.append({"field": "dataset set", "first": names_a, "rerun": names_b})
    n_fields = 0
    for n in sorted(set(names_a) & set(names_b)):
        fa, fb = flatten(a["datasets"][n]), flatten(b["datasets"][n])
        for path in sorted(set(fa) | set(fb)):
            if excluded(path):
                continue
            compared.add("datasets/*." + path)
            n_fields += 1
            if fa.get(path, "<absent>") != fb.get(path, "<absent>"):
                diffs.append({"field": f"{n}.{path}", "first": fa.get(path, "<absent>"), "rerun": fb.get(path, "<absent>")})
    for n in sorted(set(a["receipts"]) & set(b["receipts"])):
        ra, rb = a["receipts"][n], b["receipts"][n]
        if ra["input_sha256"] != rb["input_sha256"]:
            diffs.append({"field": f"receipts/{n}.input_sha256", "first": ra["input_sha256"], "rerun": rb["input_sha256"]})
        if rb["returncode"] != 0 or rb["timed_out"]:
            diffs.append({"field": f"receipts/{n}.returncode", "first": ra["returncode"], "rerun": rb["returncode"]})
    compared.update({"receipts/*.input_sha256", "receipts/*.returncode"})
    n_analysis = 0
    if b["analysis"] is None:
        diffs.append({"field": "analysis.json", "first": "present", "rerun": "absent"})
    else:
        fa, fb = flatten(a["analysis"]), flatten(b["analysis"])
        for path in sorted(set(fa) | set(fb)):
            n_analysis += 1
            if fa.get(path, "<absent>") != fb.get(path, "<absent>"):
                diffs.append({"field": f"analysis.{path}", "first": fa.get(path, "<absent>"), "rerun": fb.get(path, "<absent>")})
        compared.add("analysis.json (every field)")
    _, rec_a = v.check_all(a)
    checks_b, rec_b = v.check_all({**b, "analysis": None, "run": None})
    count_checks_b = [c for c in checks_b if c["name"].split(":")[0] in ("seal", "cohort", "split", "progress", "identity", "receipts", "counts", "paired", "divisive counts")]
    rerun_json = os.path.join(v.PKG, RERUN, "run.json")
    run_b = json.load(open(rerun_json)) if os.path.exists(rerun_json) else {}
    record = {
        "label": "clean rerun",
        "environment": "the same locked environment (environment/.venv from environment/uv.lock, CPython 3.13.14), no new build; "
                       "children run with python -B, PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX set to an empty directory, "
                       "so no existing __pycache__ file was read and none written; environment stripped to PATH, PYTHONHASHSEED=0, single-threaded BLAS",
        "commands": [
            "from the toolkit directory, PKG = package root: python3 -m prt heavy -- $PKG/environment/.venv/bin/python -B $PKG/validate/rerun_clean.py",
            "from the package root: env -i PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=results/rerun-clean/empty-pycache-prefix environment/.venv/bin/python -B scripts/analyze.py results/rerun-clean",
            "from the package root: environment/.venv/bin/python -B validate/compare_rerun.py",
        ],
        "first_run": FIRST, "rerun_dir": RERUN,
        "compared": sorted(compared), "excluded_fields": [f"datasets/*.{e}" for e in EXCLUDED],
        "tolerances": {"datasets/* (every compared field)": "exact", "analysis.json": "exact",
                       "primary mean, other machine only": 0.002},
        "n_datasets_compared": len(set(names_a) & set(names_b)), "n_dataset_fields_compared": n_fields,
        "n_analysis_fields_compared": n_analysis,
        "rerun_failed_datasets": run_b.get("failed"),
        "bytecode_files_written_under_prefix": run_b.get("bytecode_files_written_under_prefix"),
        "rerun_record_checks": {"ok": sum(c["ok"] for c in count_checks_b), "of": len(count_checks_b),
                                "failed": [c["name"] for c in count_checks_b if not c["ok"]]},
        "primary_first": rec_a.get("primary_interval"), "primary_rerun": rec_b.get("primary_interval"),
        "decision_first": rec_a.get("decision"), "decision_rerun": rec_b.get("decision"),
        "matched": not diffs and bool(rec_b) and rec_a.get("decision") == rec_b.get("decision"),
        "differences": diffs,
    }
    with open(os.path.join(v.PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1, default=float)
        f.write("\n")
    print(json.dumps({"matched": record["matched"], "n_differences": len(diffs), "fields": n_fields, "analysis_fields": n_analysis}))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
