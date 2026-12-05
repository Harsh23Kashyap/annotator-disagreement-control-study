import importlib.util
import json
import os

import numpy as np
import pandas as pd
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cohort = _load("scripts/run_cohort.py", "run_cohort")
analyze = _load("scripts/analyze.py", "analyze")
exp1 = _load("src/exp1.py", "exp1")


def _seal(pkg, rel, text="x"):
    path = os.path.join(pkg, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    cohort.integrity.seal(str(pkg), [rel])


def test_extension_refuses_without_seal(tmp_path):
    assert "no seal" in cohort.guard_extension(str(tmp_path))


def test_extension_refuses_changed_sealed_file(tmp_path):
    _seal(tmp_path, "PROTOCOL.md")
    (tmp_path / "PROTOCOL.md").write_text("edited")
    assert "seal check failed" in cohort.guard_extension(str(tmp_path))


def test_extension_refuses_existing_results(tmp_path):
    _seal(tmp_path, "PROTOCOL.md")
    (tmp_path / "results" / "extension").mkdir(parents=True)
    assert "refusing to overwrite" in cohort.guard_extension(str(tmp_path))


def test_extension_allowed_with_intact_seal(tmp_path):
    _seal(tmp_path, "PROTOCOL.md")
    assert cohort.guard_extension(str(tmp_path)) is None


def test_run_cohort_refuses_existing_dir(tmp_path):
    with pytest.raises(FileExistsError):
        cohort.run_cohort(str(tmp_path), [], 1, 1, 1)


def test_dataset_runner_refuses_overwrite(tmp_path):
    out = tmp_path / "done.json"
    out.write_text("{}")
    with pytest.raises(SystemExit):
        exp1.main(["--spam", "0", "--div", "0", "--seed", "1", "--out", str(out)])


def test_cohort_fixed_and_disjoint_from_dev():
    jobs = cohort.cohort_ids([(s, d) for s in cohort.EXT_SPAM for d in cohort.EXT_DIV], cohort.EXT_SEEDS)
    assert len(jobs) == len(set(jobs)) == 18
    assert not set(cohort.DEV_SEEDS) & set(cohort.EXT_SEEDS)


def _truth():
    return pd.DataFrame({"task": [0, 1, 2, 3], "majority_truth": [0, 1, 0, 1], "minority_truth": [1, 1, 0, 0],
                         "majority_observed": [True] * 4, "minority_observed": [True, True, False, False]})


def test_score_splits_observed_and_unobserved():
    t = _truth()
    s = exp1.score(t, {"m": {"majority": np.array([0, 1, 0, 1]), "minority": np.array([1, 0, 0, 0])}})["m"]
    assert s["majority_accuracy"] == 1.0
    assert s["minority_accuracy"] == 0.75
    assert s["minority_accuracy_observed"] == 0.5
    assert s["minority_accuracy_unobserved"] == 1.0
    assert s["unobserved_minority_label_counts"] == {"0": 2}


def test_single_label_method_scored_against_both_groups():
    s = exp1.score(_truth(), {"mv": np.array([0, 1, 0, 1])})["mv"]
    assert s["majority_accuracy"] == 1.0 and s["minority_accuracy"] == 0.5


def test_paired_counts_only_observed_items():
    p = exp1.paired_minority(_truth(), np.array([1, 0, 1, 1]), np.array([1, 1, 0, 0]))
    assert p == {"n_items": 2, "n_discordant": 1, "a_right_only": 0, "b_right_only": 1}


def _ci(lo, hi):
    return {"lo": lo, "hi": hi, "half_width": (hi - lo) / 2, "mean": (lo + hi) / 2, "n": 36, "sd": 0.01}


def test_decision_rule():
    assert analyze.decide(_ci(-0.01, 0.01), 100).startswith("tie")
    assert analyze.decide(_ci(0.012, 0.03), 100) == "NUTMEG better"
    assert analyze.decide(_ci(-0.03, -0.012), 100) == "per-subpopulation MACE better"
    assert analyze.decide(_ci(0.012, 0.03), 5).startswith("inconclusive: too few")
    assert analyze.decide(_ci(-0.03, 0.03), 100).startswith("inconclusive: interval half-width")
    # With the floor at half the margin this branch needs a wider floor to be reachable.
    assert analyze.decide(_ci(-0.005, 0.0205), 100, floor=0.02).startswith("inconclusive: interval crosses")


def test_sample_size_for_floor():
    n = analyze.n_for_half_width(0.02)
    assert analyze.stats.t.ppf(0.975, n - 1) * 0.02 / n ** 0.5 <= 0.01
    assert analyze.stats.t.ppf(0.975, n - 2) * 0.02 / (n - 1) ** 0.5 > 0.01


def test_analyze_on_two_records(tmp_path):
    base = {"div_rate": 0.8, "paired_nutmeg_vs_per_group_mace": {"n_discordant": 3},
            "competence_corr": {"nutmeg_vs_per_group_mace": 0.95, "nutmeg_vs_truth": 0.8, "per_group_mace_vs_truth": 0.85}}

    def rec(nut, pg):
        sc = lambda a: {"majority_accuracy": 1.0, "minority_accuracy": a, "minority_accuracy_observed": a,
                        "minority_accuracy_unobserved": 0.5, "unobserved_minority_label_counts": {"1": 4}}
        return {**base, "scores": {"nutmeg": sc(nut), "per_group_mace": sc(pg), "mace": sc(0.2), "majority_vote": sc(0.3)}}

    d = tmp_path / "datasets"
    d.mkdir()
    for i, (a, b) in enumerate([(0.90, 0.89), (0.88, 0.88)]):
        (d / f"r{i}.json").write_text(json.dumps(rec(a, b)))
    out = analyze.analyze(analyze.load(str(tmp_path)))
    assert out["n_datasets"] == 2
    assert out["primary"]["interval"]["mean"] == pytest.approx(0.005)
    assert out["paper_ordering"]["n_hold"] == 2
    assert out["secondary"]["nutmeg_unobserved_modal_label_share"]["mean"] == 1.0


def test_generation_is_fixed_by_seed():
    a = exp1.make_dataset(0.1, 0.5, 123)
    b = exp1.make_dataset(0.1, 0.5, 123)
    pd.testing.assert_frame_equal(a, b)
    assert len(a) == 2500 and a["worker"].nunique() == 150
    assert (a.groupby("worker")["subpopulation"].first() == "minority").sum() == 30
