"""Independent validator for the sealed extension run (results/extension).

Inputs are the raw per-dataset records, receipts, progress log and run record, the reported analysis
(analysis.json) and the seal (results/freeze.json). Rules come from PROTOCOL.md: cohort of 3 spam rates by
6 divisiveness rates with seed 1, primary endpoint = NUTMEG minus per-subpopulation MACE minority accuracy on
items with a minority annotator, mean over datasets with a 95% t-interval, margin 0.02, precision floor 0.01,
discordant floor 30. Accuracy is the share of items whose predicted label equals the subpopulation's true
label (paper, Experiment 1). Nothing from src/ or scripts/ is imported.

Usage, from the package root:
  environment/.venv/bin/python validate/validate_extension.py [--run-dir results/extension] [--dry-run]
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPAM = (0.0, 0.1, 0.25)
DIV = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
SEED = 1
DEV_SEEDS = (9000, 9001)
METHODS = ("majority_vote", "mace", "nutmeg", "per_group_mace")
N_ITEMS, N_ANNOT, N_WORKERS = 500, 2500, 150
MARGIN, FLOOR, DISCORDANT_FLOOR = 0.02, 0.01, 30
UPSTREAM = ["private/code/NUTMEG/synthetic_data_generator.py", "private/code/NUTMEG/NUTMEG/nutmeg.py",
            "private/code/NUTMEG/NUTMEG/mace.py", "private/code/NUTMEG/NUTMEG/base.py"]
EPS = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cell_name(spam, div, seed=SEED):
    return f"s{spam:g}_d{div:g}_seed{seed}"


EXPECTED = [cell_name(s, d) for s in SPAM for d in DIV]


def load(run_dir):
    ddir = os.path.join(PKG, run_dir, "datasets")
    rdir = os.path.join(PKG, run_dir, "receipts")
    b = {"datasets": {}, "receipts": {}, "run_dir": run_dir}
    for f in sorted(os.listdir(ddir)):
        if f.endswith(".json"):
            with open(os.path.join(ddir, f)) as fh:
                b["datasets"][f[:-5]] = json.load(fh)
    for f in sorted(os.listdir(rdir)):
        if f.endswith(".json.gz"):
            with gzip.open(os.path.join(rdir, f), "rt") as fh:
                b["receipts"][f[:-8]] = json.load(fh)
    with open(os.path.join(PKG, run_dir, "progress.jsonl")) as fh:
        b["progress"] = [json.loads(line) for line in fh if line.strip()]
    for key, rel in (("run", "run.json"), ("analysis", "analysis.json")):
        p = os.path.join(PKG, run_dir, rel)
        b[key] = json.load(open(p)) if os.path.exists(p) else None
    b["freeze"] = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    b["current_sha"] = {rel: sha256(os.path.join(PKG, rel)) for rel in list(b["freeze"]["files"]) + UPSTREAM}
    return b


def t_interval(xs):
    n = len(xs)
    mean = statistics.fmean(xs)
    sd = statistics.stdev(xs)
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "lo": mean - half, "hi": mean + half, "half_width": half}


def is_int(x):
    return abs(x - round(x)) < 1e-6


def decide(iv, n_discordant):
    inside = iv["lo"] > -MARGIN and iv["hi"] < MARGIN
    if inside:
        return "tie"
    if iv["lo"] > 0 or iv["hi"] < 0:
        return "inconclusive" if n_discordant < DISCORDANT_FLOOR else ("nutmeg" if iv["lo"] > 0 else "per_group_mace")
    return "inconclusive"


def close(a, b, tol=1e-12):
    if a is None or b is None:
        return a is b
    return abs(a - b) <= tol


def check_all(b):
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    ds, rc = b["datasets"], b["receipts"]
    names = sorted(ds)
    # Seal and hashes
    bad = [f for f, h in b["freeze"]["files"].items() if b["current_sha"].get(f) != h]
    add("seal: sealed files match results/freeze.json", not bad, f"{len(b['freeze']['files']) - len(bad)} of {len(b['freeze']['files'])} match" + (f"; changed {bad}" if bad else ""))
    # Cohort membership (the split: evaluation cohort only, no development seeds)
    add("cohort: dataset records are exactly the 18 registered cells", sorted(EXPECTED) == names, f"{len(names)} records, missing {sorted(set(EXPECTED) - set(names))}, extra {sorted(set(names) - set(EXPECTED))}")
    dev = [n for n in names if any(n.endswith(f"_seed{s}") for s in DEV_SEEDS)]
    add("split: no development seed in the cohort", not dev, f"development records {dev}")
    add("cohort: receipts are exactly the 18 registered cells", sorted(rc) == sorted(EXPECTED), f"{len(rc)} receipts")
    if b["run"] is not None:
        outs = sorted(os.path.basename(p)[:-5] for p in b["run"].get("outputs", []))
        add("run.json: outputs list the 18 cells, none failed", outs == sorted(EXPECTED) and b["run"].get("failed") == [] and b["run"].get("n_jobs") == 18, f"{len(outs)} outputs, failed {b['run'].get('failed')}")
    ends = [e for e in b["progress"] if e.get("event") == "end"]
    starts = [e for e in b["progress"] if e.get("event") == "start"]
    add("progress: one start and one clean end per cell", sorted(e["dataset"] for e in starts) == sorted(EXPECTED) and sorted(e["dataset"] for e in ends) == sorted(EXPECTED) and all(e["returncode"] == 0 and not e["timed_out"] for e in ends), f"{len(starts)} starts, {len(ends)} ends")
    # Per-record identity, receipts and count identities
    id_bad, rec_bad, cnt_bad, pair_bad, div_bad = [], [], [], [], []
    for n in names:
        r = ds[n]
        try:
            spam, div, seed = float(r["spam_rate"]), float(r["div_rate"]), int(r["seed"])
        except (KeyError, TypeError, ValueError):
            id_bad.append(n)
            continue
        if cell_name(spam, div, seed) != n or (r["n_restarts"], r["n_iter"], r["n_items"], r["n_annotations"], r["n_workers"]) != (1, 1000, N_ITEMS, N_ANNOT, N_WORKERS):
            id_bad.append(n)
        rcp = rc.get(n)
        if rcp is None:
            rec_bad.append(f"{n}: no receipt")
        else:
            c = rcp["cmd"]
            arg = {c[i]: c[i + 1] for i in range(2, len(c) - 1) if c[i].startswith("--") and not c[i + 1].startswith("--")}
            want_rc = (n == EXPECTED[0])
            so = json.loads(rcp["stdout"].strip().splitlines()[-1]) if rcp.get("stdout", "").strip() else {}
            probs = []
            if float(arg.get("--spam", "nan")) != spam or float(arg.get("--div", "nan")) != div or int(arg.get("--seed", -1)) != seed:
                probs.append("cmd cell differs from record")
            if (arg.get("--restarts"), arg.get("--iters")) != ("1", "1000"):
                probs.append("cmd restarts or iterations differ from protocol")
            if os.path.basename(arg.get("--out", "")) != n + ".json":
                probs.append("cmd output path differs")
            if ("--restart-check" in c) != want_rc:
                probs.append("restart check flag on the wrong dataset")
            if rcp["returncode"] != 0 or rcp["timed_out"]:
                probs.append("non-zero exit or timeout")
            if (so.get("spam_rate"), so.get("div_rate"), so.get("seed")) != (r["spam_rate"], r["div_rate"], r["seed"]) or so.get("timings") != r.get("timings"):
                probs.append("receipt stdout differs from record")
            ish = rcp.get("input_sha256", {})
            if ish.get("src/exp1.py") != b["freeze"]["files"].get("src/exp1.py"):
                probs.append("src/exp1.py hash differs from the seal")
            if any(ish.get(u) != b["current_sha"][u] for u in UPSTREAM):
                probs.append("upstream file hash differs from the current file")
            if probs:
                rec_bad.append(f"{n}: " + ", ".join(probs))
        n_obs = r["n_minority_observed"]
        n_un = N_ITEMS - n_obs
        k = {}
        for m in METHODS:
            s = r["scores"][m]
            ko, ku, ka, kmaj = s["minority_accuracy_observed"] * n_obs, s["minority_accuracy_unobserved"] * n_un, s["minority_accuracy"] * N_ITEMS, s["majority_accuracy"] * N_ITEMS
            if not all(is_int(x) for x in (ko, ku, ka, kmaj)) or round(ko) + round(ku) != round(ka) or sum(s["unobserved_minority_label_counts"].values()) != n_un:
                cnt_bad.append(f"{n}/{m}")
            k[m] = round(ko)
        p = r["paired_nutmeg_vs_per_group_mace"]
        if p["n_items"] != n_obs or p["n_discordant"] != p["a_right_only"] + p["b_right_only"] or p["a_right_only"] - p["b_right_only"] != k["nutmeg"] - k["per_group_mace"]:
            pair_bad.append(n)
        nd = r["n_divisive"]
        if (div == 0 and nd != 0) or (div == 1 and nd != N_ITEMS) or abs(nd - div * N_ITEMS) > 4 * math.sqrt(N_ITEMS * div * (1 - div)) + EPS:
            div_bad.append(f"{n}: {nd}")
    add("identity: record content matches its cell and the registered settings", not id_bad, f"{len(names) - len(id_bad)} of {len(names)}" + (f"; bad {id_bad}" if id_bad else ""))
    add("receipts: command, exit, stdout and input hashes agree with record and seal", not rec_bad, f"{len(rc) - len(rec_bad)} of {len(rc)} clean" + (f"; {rec_bad}" if rec_bad else ""))
    add("counts: every accuracy is a whole count over its denominator; observed plus unobserved equals all items", not cnt_bad, f"{len(names) * 4 - len(cnt_bad)} of {len(names) * 4} method records" + (f"; bad {cnt_bad}" if cnt_bad else ""))
    add("paired: discordant split reproduces the NUTMEG minus per-subpopulation correct count", not pair_bad, f"{len(names) - len(pair_bad)} of {len(names)}" + (f"; bad {pair_bad}" if pair_bad else ""))
    add("divisive counts: 0 at divisiveness 0, 500 at 1, within 4 binomial sd otherwise", not div_bad, f"bad {div_bad}" if div_bad else f"{len(names)} of {len(names)}")
    if id_bad or cnt_bad:
        return out, {}
    # Primary endpoint
    diffs = [ds[n]["scores"]["nutmeg"]["minority_accuracy_observed"] - ds[n]["scores"]["per_group_mace"]["minority_accuracy_observed"] for n in names]
    iv = t_interval(diffs)
    n_disc = sum(ds[n]["paired_nutmeg_vs_per_group_mace"]["n_discordant"] for n in names)
    a_only = sum(ds[n]["paired_nutmeg_vs_per_group_mace"]["a_right_only"] for n in names)
    b_only = sum(ds[n]["paired_nutmeg_vs_per_group_mace"]["b_right_only"] for n in names)
    dec = decide(iv, n_disc)
    n_need = next(m for m in range(2, 10000) if stats.t.ppf(0.975, m - 1) * iv["sd"] / math.sqrt(m) <= FLOOR)
    comp = [ds[n]["competence_corr"]["nutmeg_vs_per_group_mace"] for n in names]
    high = [n for n in names if ds[n]["div_rate"] >= 0.6]
    order_hold = [n for n in high if ds[n]["scores"]["nutmeg"]["minority_accuracy"] > max(ds[n]["scores"]["mace"]["minority_accuracy"], ds[n]["scores"]["majority_vote"]["minority_accuracy"])]
    unobs = {m: statistics.fmean(ds[n]["scores"][m]["minority_accuracy_unobserved"] for n in names) for m in METHODS}
    shares = [max(ds[n]["scores"]["nutmeg"]["unobserved_minority_label_counts"].values()) / sum(ds[n]["scores"]["nutmeg"]["unobserved_minority_label_counts"].values()) for n in names]
    by_div = {}
    for d in DIV:
        sel = [n for n in names if ds[n]["div_rate"] == d]
        by_div[f"{d:.1f}"] = {"nutmeg_minority_all": statistics.fmean(ds[n]["scores"]["nutmeg"]["minority_accuracy"] for n in sel),
                              "per_group_mace_minority_all": statistics.fmean(ds[n]["scores"]["per_group_mace"]["minority_accuracy"] for n in sel),
                              "nutmeg_minority_unobserved": statistics.fmean(ds[n]["scores"]["nutmeg"]["minority_accuracy_unobserved"] for n in sel),
                              "per_group_mace_minority_unobserved": statistics.fmean(ds[n]["scores"]["per_group_mace"]["minority_accuracy_unobserved"] for n in sel),
                              "n": len(sel)}
    maj = t_interval([ds[n]["scores"]["nutmeg"]["majority_accuracy"] - ds[n]["scores"]["per_group_mace"]["majority_accuracy"] for n in names])
    varying = [n for n in names if ds[n]["spam_rate"] > 0]
    nulls_ok = all(ds[n]["competence_corr"]["nutmeg_vs_truth"] is None for n in names if ds[n]["spam_rate"] == 0)
    truth = t_interval([ds[n]["competence_corr"]["nutmeg_vs_truth"] - ds[n]["competence_corr"]["per_group_mace_vs_truth"] for n in varying])
    rchk = ds[EXPECTED[0]].get("restart_check", {})
    rec = {"primary_endpoint": iv["mean"], "primary_interval": iv, "per_dataset_order": names, "per_dataset": diffs,
           "decision": dec, "n_discordant_items": n_disc, "nutmeg_right_only": a_only, "per_group_mace_right_only": b_only,
           "datasets_per_group_ahead": sum(x < 0 for x in diffs), "datasets_equal": sum(x == 0 for x in diffs), "datasets_nutmeg_ahead": sum(x > 0 for x in diffs),
           "items_with_minority_annotator_min_max": [min(ds[n]["n_minority_observed"] for n in names), max(ds[n]["n_minority_observed"] for n in names)],
           "n_needed_for_floor_at_this_sd": n_need,
           "mechanism_median": statistics.median(comp), "mechanism_min": min(comp), "ordering_hold": f"{len(order_hold)} of {len(high)}",
           "unobserved_minority_accuracy": unobs, "nutmeg_modal_share_mean_min": [statistics.fmean(shares), min(shares)],
           "majority_accuracy_difference": maj, "competence_vs_truth_difference": truth,
           "restart_identity": rchk}
    a = b["analysis"]
    if a is None:
        add("analysis.json present", False, "missing")
        return out, rec
    pa = a["primary"]
    add("primary: per-dataset differences match analysis.json in sorted-name order", len(pa["per_dataset"]) == len(diffs) and all(close(x, y) for x, y in zip(pa["per_dataset"], diffs)), f"{sum(close(x, y) for x, y in zip(pa['per_dataset'], diffs))} of {len(diffs)} equal")
    add("primary: mean, sd and 95% t-interval match analysis.json", all(close(pa["interval"][key], iv[key]) for key in ("mean", "sd", "lo", "hi", "half_width")) and pa["interval"]["n"] == iv["n"] == a["n_datasets"] == 18, f"recomputed mean {iv['mean']:.6f}, interval {iv['lo']:.6f} to {iv['hi']:.6f}")
    add("primary: discordant item count matches", pa["n_discordant_items"] == n_disc, f"{n_disc} recomputed, {pa['n_discordant_items']} reported")
    add("primary: decision follows the registered rule", pa["decision"].split(":")[0].strip().lower().startswith(dec.split("_")[0]) and pa["margin"] == MARGIN and pa["precision_floor"] == FLOOR, f"recomputed {dec}, reported '{pa['decision']}'")
    add("primary: precision floor met (half-width at most 0.01)", iv["half_width"] <= FLOOR, f"half-width {iv['half_width']:.6f}")
    add("primary: datasets needed for the floor at this sd", pa.get("n_needed_for_floor_at_this_sd") == n_need, f"{n_need} recomputed, {pa.get('n_needed_for_floor_at_this_sd')} reported")
    mc = a["mechanism_check"]
    add("mechanism: median and minimum competence correlation match; holds at 0.9", close(mc["median_competence_r"], rec["mechanism_median"]) and close(mc["min_competence_r"], rec["mechanism_min"]) and mc["holds"] == (rec["mechanism_median"] >= 0.9), f"median {rec['mechanism_median']:.4f}, min {rec['mechanism_min']:.4f}")
    po = a["paper_ordering"]
    add("ordering: count of datasets at divisiveness 0.6 or more where the paper's ordering holds", po["n_datasets_checked"] == len(high) and po["n_hold"] == len(order_hold), f"{len(order_hold)} of {len(high)} recomputed, {po['n_hold']} of {po['n_datasets_checked']} reported")
    sc = a["secondary"]
    add("secondary: unobserved-item minority accuracy per method", all(close(sc["unobserved_minority_accuracy"][m], unobs[m]) for m in METHODS), json.dumps({m: round(v, 6) for m, v in unobs.items()}))
    sh = sc["nutmeg_unobserved_modal_label_share"]
    add("secondary: NUTMEG modal-label share on unobserved items", close(sh["mean"], statistics.fmean(shares)) and close(sh["min"], min(shares)), f"mean {statistics.fmean(shares):.4f}, min {min(shares):.4f}")
    add("secondary: by-divisiveness means", set(sc["by_divisiveness"]) == set(by_div) and all(close(sc["by_divisiveness"][d][key], v) for d in by_div for key, v in by_div[d].items()), f"{len(by_div)} levels")
    add("secondary: majority accuracy difference interval", all(close(sc["majority_accuracy_difference"][key], maj[key]) for key in ("n", "mean", "sd", "lo", "hi", "half_width")), f"mean {maj['mean']:.6f}")
    add("secondary: competence-vs-truth difference on the 12 datasets with spam above 0", nulls_ok and len(varying) == 12 and all(close(sc["competence_vs_truth_difference"][key], truth[key]) for key in ("n", "mean", "sd", "lo", "hi", "half_width")), f"n {len(varying)}, mean {truth['mean']:.6f}")
    add("secondary: restart identity on the first dataset (10 restarts give the same NUTMEG labels)", rchk.get("other_n_restarts") == 10 and rchk.get("identical_nutmeg_labels") is True and all("restart_check" not in ds[n] for n in names if n != EXPECTED[0]), json.dumps(rchk))
    return out, rec


CORRUPTIONS = []


def corruption(name):
    def wrap(fn):
        CORRUPTIONS.append((name, fn))
        return fn
    return wrap


@corruption("reorder: swap two entries of the reported per-dataset primary list")
def _c1(b):
    p = b["analysis"]["primary"]["per_dataset"]
    i, j = next((i, j) for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] != p[j])
    p[i], p[j] = p[j], p[i]


@corruption("reorder: swap the contents of two dataset records")
def _c2(b):
    d = b["datasets"]
    d["s0.1_d0.2_seed1"], d["s0.25_d0.4_seed1"] = d["s0.25_d0.4_seed1"], d["s0.1_d0.2_seed1"]


@corruption("score change: NUTMEG observed minority accuracy up by one item in one dataset")
def _c3(b):
    r = b["datasets"]["s0.25_d0.4_seed1"]
    r["scores"]["nutmeg"]["minority_accuracy_observed"] += 1 / r["n_minority_observed"]


@corruption("score change: reported cohort mean moved by 0.001")
def _c4(b):
    b["analysis"]["primary"]["interval"]["mean"] += 0.001


@corruption("membership change: drop one dataset")
def _c5(b):
    del b["datasets"]["s0_d0.6_seed1"]


@corruption("membership change: add a development-seed dataset")
def _c6(b):
    r = copy.deepcopy(b["datasets"]["s0.1_d0.4_seed1"])
    r["seed"] = 9001
    b["datasets"]["s0.1_d0.4_seed9001"] = r


@corruption("label flip: swap the NUTMEG and per-subpopulation MACE labels in one dataset")
def _c7(b):
    s = b["datasets"]["s0.25_d0.4_seed1"]["scores"]
    s["nutmeg"], s["per_group_mace"] = s["per_group_mace"], s["nutmeg"]


@corruption("label flip: reported decision changed to NUTMEG better")
def _c8(b):
    b["analysis"]["primary"]["decision"] = "NUTMEG better: interval above 0"


@corruption("label flip: one NUTMEG unobserved prediction moved to the other label")
def _c9(b):
    c = b["datasets"]["s0_d0_seed1"]["scores"]["nutmeg"]["unobserved_minority_label_counts"]
    top = max(c, key=c.get)
    c[top] -= 1
    other = "0" if top == "1" else "1"
    c[other] = c.get(other, 0) + 1


@corruption("hash change: one receipt's src/exp1.py hash altered")
def _c10(b):
    b["receipts"]["s0.1_d0.8_seed1"]["input_sha256"]["src/exp1.py"] = "0" * 64


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default=os.path.join("results", "extension"))
    ap.add_argument("--out", default=os.path.join("results", "extension-validation.json"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    b = load(a.run_dir)
    checks, rec = check_all(b)
    tests = []
    for name, fn in CORRUPTIONS:
        bc = copy.deepcopy(b)
        fn(bc)
        try:
            cc, _ = check_all(bc)
            failed = [c["name"] for c in cc if not c["ok"]]
        except (KeyError, TypeError, ValueError, StopIteration) as e:
            failed = [f"validator raised {type(e).__name__}"]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    rel_inputs = [os.path.join(a.run_dir, "datasets", n + ".json") for n in sorted(b["datasets"])] + \
                 [os.path.join(a.run_dir, "receipts", n + ".json.gz") for n in sorted(b["receipts"])] + \
                 [os.path.join(a.run_dir, f) for f in ("progress.jsonl", "run.json", "analysis.json")] + \
                 [os.path.join("results", "freeze.json"), "PROTOCOL.md"]
    record = {"validator": "validate/validate_extension.py",
              "command": "from the package root: environment/.venv/bin/python validate/validate_extension.py",
              "inputs": {p: sha256(os.path.join(PKG, p)) for p in rel_inputs if os.path.exists(os.path.join(PKG, p))},
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": rec}
    text = json.dumps(record, indent=1, default=float)
    if a.dry_run:
        print(text)
    else:
        with open(os.path.join(PKG, a.out), "x") as f:
            f.write(text + "\n")
    print(json.dumps({"passed": record["passed"], "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests)}), file=sys.stderr)
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
