"""One NUTMEG Experiment 1 dataset: generate, fit the methods, score per subpopulation.

The generator, MACE and NUTMEG come unmodified from github.com/jonathanivey/NUTMEG at commit
42613c037ade637c822f91d9ffea4b60bac9af6d (MIT), cloned into private/code/NUTMEG.
Settings follow experiments/generate_exp1_data.py and experiments/run_exp1_comparison.py.
"""
import argparse
import json
import os
import random
import sys
import time
import warnings

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = os.path.join(PKG, "private", "code", "NUTMEG")


def _package_relative_warning(message, category, filename, lineno, file=None, line=None):
    # Warnings land in public receipts; print their file paths relative to the package, not the home directory.
    rel = os.path.relpath(filename, PKG) if filename.startswith(PKG) else os.path.basename(filename)
    (file or sys.stderr).write(warnings.formatwarning(message, category, rel, lineno, line))


warnings.showwarning = _package_relative_warning
SUBPOPS = ("majority", "minority")


def _upstream():
    if CODE not in sys.path:
        sys.path.insert(0, CODE)
    from synthetic_data_generator import generate_synth_data
    from NUTMEG.mace import MACE
    from NUTMEG.nutmeg import NUTMEG
    return generate_synth_data, MACE, NUTMEG


def make_dataset(spam_rate, div_rate, seed):
    generate_synth_data, _, _ = _upstream()
    # The upstream generator draws from the global numpy and random states; seeding both fixes the dataset.
    np.random.seed(seed)
    random.seed(seed)
    df = generate_synth_data(500, 2, 5, 20, {"majority": 0.8, "minority": 0.2},
                             {"majority": spam_rate, "minority": spam_rate}, div_rate,
                             {"majority": 0, "minority": 0}, return_truths=True)
    # Upstream sorts so that the majority is the first subpopulation NUTMEG factorizes.
    df = df.sort_values("subpopulation").rename(columns={"annotator": "worker"})
    for col in ("label", "majority_truth", "minority_truth"):
        df[col] = df[col].astype(int)
    return df.reset_index(drop=True)


def truth_table(df):
    truth = df[["task", "majority_truth", "minority_truth"]].drop_duplicates("task").reset_index(drop=True)
    observed = df.groupby("task")["subpopulation"].agg(set)
    for g in SUBPOPS:
        truth[f"{g}_observed"] = truth["task"].map(lambda t, g=g: g in observed[t])
    return truth


def majority_vote(df, tasks):
    votes = df.groupby("task")["label"].mean().round().astype(int)
    return tasks.map(votes).to_numpy()


def fit_mace(df, tasks, n_restarts, n_iter):
    _, MACE, _ = _upstream()
    model = MACE(n_iter=n_iter, n_restarts=n_restarts)
    model.fit(df[["task", "worker", "label"]])
    competence = pd.Series(model.spamming_[:, 1], index=pd.factorize(df["worker"])[1])
    return tasks.map(model.labels_).to_numpy(), competence


def fit_nutmeg(df, tasks, n_restarts, n_iter):
    _, _, NUTMEG = _upstream()
    model = NUTMEG(n_iter=n_iter, n_restarts=n_restarts)
    model.fit(df)
    task_names = pd.factorize(df["task"])[1]
    subpop_names = list(pd.factorize(df["subpopulation"])[1])
    labels = pd.DataFrame(model.labels_.astype(int), index=task_names, columns=subpop_names)
    competence = pd.Series(model.spamming_[:, 1], index=pd.factorize(df["worker"])[1])
    preds = {g: tasks.map(labels[g]).to_numpy() for g in SUBPOPS}
    return preds, competence


def fit_per_group_mace(df, tasks, n_restarts, n_iter):
    """MACE fitted on each subpopulation's annotations alone: the same information NUTMEG receives.

    An item no member of a group labelled takes the other group's per-group label (fallback rule fixed in PROTOCOL.md).
    """
    preds, competence = {}, []
    for g in SUBPOPS:
        part = df[df["subpopulation"] == g]
        p, c = fit_mace(part, tasks, n_restarts, n_iter)
        preds[g] = p
        competence.append(c)
    for g, other in (("minority", "majority"), ("majority", "minority")):
        missing = pd.isna(preds[g])
        preds[g] = np.where(missing, preds[other], preds[g])
    return {g: preds[g].astype(int) for g in SUBPOPS}, pd.concat(competence)


def accuracy(pred, truth, mask=None):
    pred, truth = np.asarray(pred), np.asarray(truth)
    if mask is not None:
        mask = np.asarray(mask, dtype=bool)
        if not mask.any():
            return None
        pred, truth = pred[mask], truth[mask]
    return float((pred == truth).mean())


def score(truth, preds):
    obs = truth["minority_observed"].to_numpy()
    out = {}
    for name, p in preds.items():
        maj, mino = (p["majority"], p["minority"]) if isinstance(p, dict) else (p, p)
        out[name] = {
            "majority_accuracy": accuracy(maj, truth["majority_truth"]),
            "minority_accuracy": accuracy(mino, truth["minority_truth"]),
            "minority_accuracy_observed": accuracy(mino, truth["minority_truth"], obs),
            "minority_accuracy_unobserved": accuracy(mino, truth["minority_truth"], ~obs),
            "unobserved_minority_label_counts": {str(k): int(v) for k, v in
                                                 pd.Series(np.asarray(mino)[~obs]).value_counts().items()},
        }
    return out


def paired_minority(truth, pred_a, pred_b):
    """Item-level comparison of two methods' minority labels on items with a minority annotator."""
    obs = truth["minority_observed"].to_numpy()
    y = truth["minority_truth"].to_numpy()[obs]
    a, b = np.asarray(pred_a)[obs] == y, np.asarray(pred_b)[obs] == y
    return {"n_items": int(obs.sum()), "n_discordant": int((a != b).sum()),
            "a_right_only": int((a & ~b).sum()), "b_right_only": int((b & ~a).sum())}


def true_competence(df):
    return 1.0 - df.groupby("worker")["spamming_rate"].first()


def corr(a, b):
    a, b = a.align(b, join="inner")
    if len(a) < 3 or a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def run_one(spam_rate, div_rate, seed, n_restarts, n_iter, restart_check=False):
    t0 = time.time()
    df = make_dataset(spam_rate, div_rate, seed)
    truth = truth_table(df)
    tasks = truth["task"]
    timings = {"generate_s": round(time.time() - t0, 2)}
    preds = {"majority_vote": majority_vote(df, tasks)}
    t = time.time()
    preds["mace"], comp_mace = fit_mace(df, tasks, n_restarts, n_iter)
    timings["mace_s"] = round(time.time() - t, 2)
    t = time.time()
    preds["nutmeg"], comp_nutmeg = fit_nutmeg(df, tasks, n_restarts, n_iter)
    timings["nutmeg_s"] = round(time.time() - t, 2)
    t = time.time()
    preds["per_group_mace"], comp_pg = fit_per_group_mace(df, tasks, n_restarts, n_iter)
    timings["per_group_mace_s"] = round(time.time() - t, 2)
    record = {
        "spam_rate": spam_rate, "div_rate": div_rate, "seed": seed, "n_restarts": n_restarts, "n_iter": n_iter,
        "n_items": int(len(truth)), "n_annotations": int(len(df)), "n_workers": int(df["worker"].nunique()),
        "n_minority_observed": int(truth["minority_observed"].sum()),
        "n_divisive": int((truth["majority_truth"] != truth["minority_truth"]).sum()),
        "scores": score(truth, preds),
        "paired_nutmeg_vs_per_group_mace": paired_minority(truth, preds["nutmeg"]["minority"],
                                                           preds["per_group_mace"]["minority"]),
        "competence_corr": {
            "nutmeg_vs_per_group_mace": corr(comp_nutmeg, comp_pg),
            "nutmeg_vs_truth": corr(comp_nutmeg, true_competence(df)),
            "mace_vs_truth": corr(comp_mace, true_competence(df)),
            "per_group_mace_vs_truth": corr(comp_pg, true_competence(df)),
        },
        "timings": timings,
    }
    if restart_check:
        t = time.time()
        alt, _ = fit_nutmeg(df, tasks, 1 if n_restarts != 1 else 10, n_iter)
        record["restart_check"] = {
            "other_n_restarts": 1 if n_restarts != 1 else 10,
            "identical_nutmeg_labels": bool(all((alt[g] == preds["nutmeg"][g]).all() for g in SUBPOPS)),
            "seconds": round(time.time() - t, 2),
        }
    return record


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--spam", type=float, required=True)
    ap.add_argument("--div", type=float, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--restarts", type=int, default=1)
    ap.add_argument("--iters", type=int, default=1000)
    ap.add_argument("--restart-check", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if os.path.exists(a.out):
        sys.exit(f"refusing to overwrite {a.out}")
    rec = run_one(a.spam, a.div, a.seed, a.restarts, a.iters, a.restart_check)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: rec[k] for k in ("spam_rate", "div_rate", "seed", "timings")}))


if __name__ == "__main__":
    main()
