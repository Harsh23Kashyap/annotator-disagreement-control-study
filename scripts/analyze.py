"""Primary endpoint, decision and secondary measures for a cohort run, as fixed in PROTOCOL.md.

Usage: analyze.py <run_dir> [--out <file>]. Writes <run_dir>/analysis.json by default and never overwrites.
"""
import argparse
import glob
import json
import math
import os
import statistics
import sys

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

MARGIN = 0.02
PRECISION_FLOOR = 0.01
DISCORDANT_FLOOR = 30
MECHANISM_MIN_MEDIAN_R = 0.9
ORDERING_MIN_DIV = 0.6


def load(run_dir):
    paths = sorted(glob.glob(os.path.join(run_dir, "datasets", "*.json"))) or sorted(glob.glob(os.path.join(run_dir, "*.json")))
    recs = []
    for p in paths:
        with open(p) as f:
            rec = json.load(f)
        if "scores" in rec:
            recs.append(rec)
    return recs


def t_interval(values, level=0.95):
    n = len(values)
    mean = statistics.fmean(values)
    if n < 2:
        return {"n": n, "mean": mean, "sd": None, "lo": None, "hi": None, "half_width": None}
    sd = statistics.stdev(values)
    half = stats.t.ppf(0.5 + level / 2, n - 1) * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "lo": mean - half, "hi": mean + half, "half_width": half}


def n_for_half_width(sd, target=PRECISION_FLOOR, level=0.95):
    """Smallest n whose t-interval half-width at this sd is at most target."""
    if sd is None or sd == 0:
        return 2
    n = 2
    while stats.t.ppf(0.5 + level / 2, n - 1) * sd / math.sqrt(n) > target:
        n += 1
    return n


def decide(ci, n_discordant, margin=MARGIN, floor=PRECISION_FLOOR, discordant_floor=DISCORDANT_FLOOR):
    if ci["half_width"] is None or ci["half_width"] > floor:
        return "inconclusive: interval half-width above the precision floor"
    if -margin < ci["lo"] and ci["hi"] < margin:
        return "tie: interval inside the equivalence margin"
    if ci["lo"] > 0:
        if n_discordant < discordant_floor:
            return "inconclusive: too few discordant items for a directional claim"
        return "NUTMEG better"
    if ci["hi"] < 0:
        if n_discordant < discordant_floor:
            return "inconclusive: too few discordant items for a directional claim"
        return "per-subpopulation MACE better"
    return "inconclusive: interval crosses zero and a margin"


def analyze(recs):
    diffs = [r["scores"]["nutmeg"]["minority_accuracy_observed"] - r["scores"]["per_group_mace"]["minority_accuracy_observed"]
             for r in recs]
    ci = t_interval(diffs)
    n_disc = sum(r["paired_nutmeg_vs_per_group_mace"]["n_discordant"] for r in recs)
    corr = [r["competence_corr"]["nutmeg_vs_per_group_mace"] for r in recs
            if r["competence_corr"]["nutmeg_vs_per_group_mace"] is not None]
    ordering = [r for r in recs if r["div_rate"] >= ORDERING_MIN_DIV]
    ordering_ok = [r["scores"]["nutmeg"]["minority_accuracy"] > max(r["scores"]["mace"]["minority_accuracy"],
                                                                    r["scores"]["majority_vote"]["minority_accuracy"])
                   for r in ordering]

    def unobs(method):
        vals = [r["scores"][method]["minority_accuracy_unobserved"] for r in recs
                if r["scores"][method]["minority_accuracy_unobserved"] is not None]
        return statistics.fmean(vals) if vals else None

    def modal_share(r):
        counts = r["scores"]["nutmeg"]["unobserved_minority_label_counts"]
        total = sum(counts.values())
        return max(counts.values()) / total if total else None

    shares = [s for s in (modal_share(r) for r in recs) if s is not None]
    by_div = {}
    for r in recs:
        by_div.setdefault(r["div_rate"], []).append(r)
    maj_diff = t_interval([r["scores"]["nutmeg"]["majority_accuracy"] - r["scores"]["per_group_mace"]["majority_accuracy"]
                           for r in recs])
    truth_corr = [(r["competence_corr"]["nutmeg_vs_truth"], r["competence_corr"]["per_group_mace_vs_truth"]) for r in recs
                  if None not in (r["competence_corr"]["nutmeg_vs_truth"], r["competence_corr"]["per_group_mace_vs_truth"])]
    return {
        "n_datasets": len(recs),
        "primary": {"endpoint": "NUTMEG minus per-subpopulation MACE, minority accuracy on items with a minority annotator",
                    "per_dataset": diffs, "interval": ci, "n_discordant_items": n_disc,
                    "decision": decide(ci, n_disc), "margin": MARGIN, "precision_floor": PRECISION_FLOOR,
                    "n_needed_for_floor_at_this_sd": n_for_half_width(ci["sd"])},
        "mechanism_check": {"median_competence_r": statistics.median(corr) if corr else None,
                            "min_competence_r": min(corr) if corr else None,
                            "holds": bool(corr) and statistics.median(corr) >= MECHANISM_MIN_MEDIAN_R},
        "paper_ordering": {"n_datasets_checked": len(ordering), "n_hold": int(sum(ordering_ok)),
                           "rule": f"NUTMEG minority accuracy above MACE and majority vote at divisiveness >= {ORDERING_MIN_DIV}"},
        "secondary": {
            "unobserved_minority_accuracy": {m: unobs(m) for m in ("nutmeg", "per_group_mace", "mace", "majority_vote")},
            "nutmeg_unobserved_modal_label_share": {"mean": statistics.fmean(shares) if shares else None,
                                                    "min": min(shares) if shares else None},
            "by_divisiveness": {str(d): {
                "nutmeg_minority_all": statistics.fmean(r["scores"]["nutmeg"]["minority_accuracy"] for r in rs),
                "per_group_mace_minority_all": statistics.fmean(r["scores"]["per_group_mace"]["minority_accuracy"] for r in rs),
                "nutmeg_minority_unobserved": statistics.fmean(r["scores"]["nutmeg"]["minority_accuracy_unobserved"] for r in rs),
                "per_group_mace_minority_unobserved": statistics.fmean(
                    r["scores"]["per_group_mace"]["minority_accuracy_unobserved"] for r in rs),
                "n": len(rs)} for d, rs in sorted(by_div.items())},
            "majority_accuracy_difference": maj_diff,
            "competence_vs_truth_difference": t_interval([a - b for a, b in truth_corr]) if truth_corr else None,
        },
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    recs = load(a.run_dir)
    if not recs:
        sys.exit(f"no dataset records under {a.run_dir}")
    result = analyze(recs)
    out = a.out or os.path.join(a.run_dir, "analysis.json")
    with integrity.open_new(out) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"n": result["n_datasets"], "primary": result["primary"]["interval"],
                      "decision": result["primary"]["decision"], "mechanism": result["mechanism_check"],
                      "ordering": result["paper_ordering"]}, indent=1))


if __name__ == "__main__":
    main()
