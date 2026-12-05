"""Clean rerun of the sealed extension cohort into results/rerun-clean/.

Same locked interpreter (environment/.venv), no new environment build. Bytecode is off: every child runs
with -B and PYTHONDONTWRITEBYTECODE=1, and PYTHONPYCACHEPREFIX points at an empty directory, so no
existing __pycache__ file is read and none is written. The cohort (3 spam rates by 6 divisiveness rates,
seed 1, 1 restart, 1000 iterations, restart check on the first dataset) is written out here from
PROTOCOL.md; the producer's runner is not imported. Each dataset runs src/exp1.py as a subprocess, which
fits all four methods (majority vote, MACE, NUTMEG, per-subpopulation MACE).
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

OUT = os.path.join("results", "rerun-clean")
SPAM = ("0.0", "0.1", "0.25")
DIV = ("0.0", "0.2", "0.4", "0.6", "0.8", "1.0")
SEED = "1"
UPSTREAM = [os.path.join("private", "code", "NUTMEG", rel) for rel in
            ("synthetic_data_generator.py", "NUTMEG/nutmeg.py", "NUTMEG/mace.py", "NUTMEG/base.py")]
SCRIPT = os.path.join("src", "exp1.py")


def name(spam, div):
    return f"s{float(spam):g}_d{float(div):g}_seed{SEED}"


def main():
    os.chdir(PKG)
    os.makedirs(OUT, exist_ok=False)
    for sub in ("datasets", "receipts", "empty-pycache-prefix"):
        os.makedirs(os.path.join(OUT, sub))
    env = {"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
           "MKL_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1", "MPLBACKEND": "Agg",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": os.path.join(OUT, "empty-pycache-prefix")}
    jobs = [(s, d) for s in SPAM for d in DIV]
    progress = os.path.join(OUT, "progress.jsonl")
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")

    def one(idx_job):
        idx, (spam, div) = idx_job
        n = name(spam, div)
        out = os.path.join(OUT, "datasets", n + ".json")
        cmd = [os.path.join("environment", ".venv", "bin", "python"), "-B", SCRIPT, "--spam", spam, "--div", div,
               "--seed", SEED, "--restarts", "1", "--iters", "1000", "--out", out]
        if idx == 0:
            cmd.append("--restart-check")
        integrity.append_progress(progress, {"event": "start", "dataset": n, "t": time.time()})
        rec = integrity.run_with_receipt(cmd, os.path.join(OUT, "receipts", n + ".json.gz"), cwd=".",
                                         timeout=3600, env=env, inputs=UPSTREAM + [SCRIPT])
        integrity.append_progress(progress, {"event": "end", "dataset": n, "returncode": rec["returncode"],
                                             "seconds": rec["seconds"], "timed_out": rec["timed_out"]})
        return n, rec["returncode"], out

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(one, enumerate(jobs)))
    leftovers = [os.path.join(r, f) for r, _, fs in os.walk(os.path.join(OUT, "empty-pycache-prefix")) for f in fs]
    summary = {"started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "n_jobs": len(jobs),
               "failed": [n for n, rc, _ in results if rc != 0],
               "outputs": [o for n, rc, o in results if rc == 0 and os.path.exists(o)],
               "bytecode_files_written_under_prefix": len(leftovers), "env": env}
    with integrity.open_new(os.path.join(OUT, "run.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({"failed": summary["failed"], "n_outputs": len(summary["outputs"])}))
    return 0 if not summary["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
