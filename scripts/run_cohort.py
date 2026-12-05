"""Run src/exp1.py over a cohort of (spam, divisiveness, seed) datasets, one gzip receipt per dataset.

--stage dev runs a development slice given on the command line (before the seal).
--stage extension runs the cohort fixed in PROTOCOL.md; it checks the seal first and never overwrites results.
"""
import argparse
import itertools
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

# Package-relative paths: the runner works from the package root, so receipts carry no home-directory path.
PYTHON = os.path.join("environment", ".venv", "bin", "python")
EXP1 = os.path.join("src", "exp1.py")
UPSTREAM = [os.path.join("private", "code", "NUTMEG", rel) for rel in
            ("synthetic_data_generator.py", "NUTMEG/nutmeg.py", "NUTMEG/mace.py", "NUTMEG/base.py")]

# Evaluation cohort fixed at registration (PROTOCOL.md, Evaluation cohort).
EXT_SPAM = (0.0, 0.1, 0.25)
EXT_DIV = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
EXT_SEEDS = (1,)
EXT_RESTARTS = 1
EXT_ITERS = 1000
EXT_WORKERS = 8
DEV_SEEDS = (9000, 9001)

CLEAN_ENV = {"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
             "MKL_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1", "MPLBACKEND": "Agg"}


def cohort_ids(cells, seeds):
    return [(s, d, seed) for (s, d), seed in itertools.product(cells, seeds)]


def dataset_name(spam, div, seed):
    return f"s{spam:g}_d{div:g}_seed{seed}"


def run_cohort(out_dir, jobs, restarts, iters, workers, restart_check="none"):
    os.makedirs(out_dir, exist_ok=False)
    progress = os.path.join(out_dir, "progress.jsonl")
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")

    def one(idx_job):
        idx, (spam, div, seed) = idx_job
        name = dataset_name(spam, div, seed)
        out = os.path.relpath(os.path.join(out_dir, "datasets", name + ".json"), PKG)
        cmd = [PYTHON, EXP1, "--spam", str(spam), "--div", str(div), "--seed", str(seed),
               "--restarts", str(restarts), "--iters", str(iters), "--out", out]
        if restart_check == "all" or (restart_check == "first" and idx == 0):
            cmd.append("--restart-check")
        integrity.append_progress(progress, {"event": "start", "dataset": name, "t": time.time()})
        rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, "receipts", name + ".json.gz"),
                                         cwd=".", timeout=3600, env=CLEAN_ENV, inputs=UPSTREAM + [EXP1])
        integrity.append_progress(progress, {"event": "end", "dataset": name, "returncode": rec["returncode"],
                                             "seconds": rec["seconds"], "timed_out": rec["timed_out"]})
        return name, rec["returncode"], out

    os.makedirs(os.path.join(out_dir, "datasets"))
    os.makedirs(os.path.join(out_dir, "receipts"))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(one, enumerate(jobs)))
    summary = {
        "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "n_jobs": len(jobs), "restarts": restarts, "iters": iters,
        "failed": [n for n, rc, _ in results if rc != 0],
        "outputs": [o for n, rc, o in results if rc == 0 and os.path.exists(o)],
    }
    with integrity.open_new(os.path.join(out_dir, "run.json")) as f:
        json.dump(summary, f, indent=1)
    return summary


def guard_extension(pkg):
    """Reason to refuse the sealed run, or None when the seal is intact and no results exist yet."""
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return "no seal at results/freeze.json; refusing to run the extension"
    changed = integrity.check_seal(pkg)
    if changed:
        return "seal check failed: " + "; ".join(changed)
    if os.path.exists(os.path.join(pkg, "results", "extension")) or \
            os.path.exists(os.path.join(pkg, "results", "extension-run.json")):
        return "extension results already exist; refusing to overwrite (write an AMENDMENT and a new run dir)"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("dev", "extension"), required=True)
    ap.add_argument("--cells", help="dev only: comma list of spam:div")
    ap.add_argument("--seeds", help="dev only: comma list of seeds")
    ap.add_argument("--restarts", type=int, default=10)
    ap.add_argument("--iters", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", help="dev only: output directory under results/dev/")
    ap.add_argument("--restart-check", action="store_true", help="dev only: refit NUTMEG with another restart count")
    a = ap.parse_args(argv)
    os.chdir(PKG)

    if a.stage == "extension":
        refusal = guard_extension(PKG)
        if refusal:
            sys.exit(refusal)
        out_dir = os.path.join(PKG, "results", "extension")
        jobs = cohort_ids(list(itertools.product(EXT_SPAM, EXT_DIV)), EXT_SEEDS)
        summary = run_cohort(out_dir, jobs, EXT_RESTARTS, EXT_ITERS, EXT_WORKERS, restart_check="first")
        record = {"ran": True, "exit_code": 0 if not summary["failed"] else 1, "failure_kept": bool(summary["failed"]),
                  "outputs": summary["outputs"] + ["results/extension/run.json"], **summary}
        with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
            json.dump(record, f, indent=1)
        print(json.dumps({"failed": summary["failed"], "n_outputs": len(summary["outputs"])}))
        return 0 if not summary["failed"] else 1

    seeds = tuple(int(x) for x in a.seeds.split(","))
    if set(seeds) & set(EXT_SEEDS):
        sys.exit("dev seeds must not overlap the evaluation seeds")
    cells = [tuple(float(v) for v in c.split(":")) for c in a.cells.split(",")]
    out_dir = os.path.join(PKG, a.out)
    if not os.path.abspath(out_dir).startswith(os.path.join(PKG, "results", "dev")):
        sys.exit("dev output must live under results/dev/")
    summary = run_cohort(out_dir, cohort_ids(cells, seeds), a.restarts, a.iters, a.workers,
                         restart_check="all" if a.restart_check else "none")
    print(json.dumps({"failed": summary["failed"], "n_outputs": len(summary["outputs"])}))
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
