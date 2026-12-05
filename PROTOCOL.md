# Protocol: NUTMEG against an equally informed control in Experiment 1

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 and sealed with `python3 -m prt seal` (results/freeze.json lists every sealed file and its sha256). Data seen before the seal: results/exposure-ledger.md (released figure data, one timing dataset with seed 9000, six development datasets with seed 9001). The evaluation seed has not been used.

## Question

In NUTMEG's Experiment 1 design, does NUTMEG recover the minority subpopulation's labels better than MACE fitted separately on each subpopulation's annotations, a control that receives the same annotations and the same subpopulation labels?

## Hypothesis

On items with at least one minority annotator, NUTMEG's minority accuracy equals the per-subpopulation MACE's within 0.02 absolute. Mechanism: each annotator belongs to one subpopulation and each subpopulation's truth has its own uniform prior, so NUTMEG's likelihood factorizes by subpopulation and the per-subpopulation fit estimates the same quantities; the gain over single-label methods in Figure 4 then comes from the group labels. Mechanism check: the per-dataset Pearson correlation between the two fits' annotator competence estimates; the mechanism holds if the median over the cohort is at least 0.9.

## Data

Synthetic datasets from the authors' generator (synthetic_data_generator.py at commit 42613c0, unmodified) with Experiment 1's settings: 500 items, 2 labels, 5 annotators per item, at most 20 items per annotator, 150 annotators (120 majority, 30 minority), each annotator's spam rate drawn from Beta(r, 1 minus r) where r is the cell's spam rate, divisiveness rate d, within-group variability 0. Each dataset is fixed by one integer seed applied to numpy's global random state and Python's random module (src/exp1.py, make_dataset).

## Evaluation cohort

- Rule fixed now: spam rates 0, 0.1 and 0.25 by divisiveness rates 0, 0.2, 0.4, 0.6, 0.8 and 1.0, one dataset per cell with seed 1: 18 datasets (scripts/run_cohort.py, EXT_SPAM, EXT_DIV, EXT_SEEDS).
- Independent unit: the dataset. Every dataset has its own annotators, items and draws.
- Development slice used before the seal: seeds 9000 and 9001 (7 datasets), never part of the cohort. The runner refuses development seeds that overlap the evaluation seed.
- Why 18: the discriminating-power check (Analysis plan) shows that 4 datasets would clear the precision floor even at the upper 95% bound of the development standard deviation, but fewer than 18 would leave cells of the 3 by 6 grid empty, and the ordering check and the per-divisiveness secondary measures need every cell. 18 is one dataset per cell. The pre-check draft used 2 seeds per cell (36 datasets); it was cut to 18 after the check.

## Methods

- NUTMEG: NUTMEG/nutmeg.py (unmodified), n_iter 1000, 1 restart, other defaults. In the development slice 1 restart gave the same labels as the authors' 10 restarts in 6 of 6 datasets, because every restart starts from random_state 0.
- Per-subpopulation MACE (control): NUTMEG/mace.py (unmodified) fitted once on the majority's annotations and once on the minority's, n_iter 1000, 1 restart.
- Also scored: MACE on all annotations and majority vote (rounded mean label), as in the authors' script.
- Items no member of a group labelled: NUTMEG uses its own unobserved-subpopulation path; the per-subpopulation fit takes the other group's label. These items are outside the primary endpoint.
- Runner: scripts/run_cohort.py --stage extension, 8 worker processes, one gzip receipt per dataset (prt.integrity.run_with_receipt), progress in results/extension/progress.jsonl, environment stripped to PATH, PYTHONHASHSEED=0 and single-threaded BLAS. It checks the seal before starting and refuses to write into existing results.
- Analysis: scripts/analyze.py results/extension.

## Control

MACE fitted per subpopulation is the strongest equally informed control available here: the same annotations, the same subpopulation labels, the same annotator model (competence plus a spamming distribution), the same priors (Beta(0.5, 0.5), Dirichlet 10), the same variational updates and the same iteration count. It differs from NUTMEG only in fitting each subpopulation alone.

## Primary endpoint

Per dataset: NUTMEG's minority accuracy minus the per-subpopulation MACE's minority accuracy, on items with at least one minority annotator. Cohort estimate: the mean over the 18 datasets with a 95% t-interval. Numerical target: the interval lies inside (minus 0.02, plus 0.02).

## Analysis plan

- Independent unit and clustering: items are clustered within datasets; the analysis works on one difference per dataset, so the dataset is the unit and no item-level test is pooled across datasets.
- Discriminating-power check, development slice (6 datasets, seed 9001): per-dataset differences -0.0057, -0.0029, 0.0029, 0, 0, 0; standard deviation 0.0030 (upper 95% bound 0.0062 from the chi-square interval with 5 degrees of freedom). At 18 datasets the interval half-width is 0.0015 at the development standard deviation and 0.0031 at its upper bound, both under the floor. The minimum detectable effect (two-sided alpha 0.05, power 0.8) is 0.0021 to 0.0043, under the 0.02 margin. The paper's ordering is resolved per dataset: at divisiveness 1.0 NUTMEG's minority accuracy exceeded MACE's and majority vote's by 0.668 to 0.826 in the development slice, against a binomial standard deviation near 0.02 on 500 items.
- Precision floor: half-width at most 0.01 (half the margin); above it the result is inconclusive.
- Equivalence margin: 0.02 absolute.
- Discordant-pair floor: a directional claim (either method better) needs at least 30 items, summed over the cohort, on which exactly one of the two methods is right. The development slice had 10 such items in 6 datasets, all at spam 0.25.
- Decision (scripts/analyze.py, decide): tie if the interval is inside the margin; NUTMEG better if the interval is above 0 and not inside the margin; per-subpopulation MACE better if the interval is below 0 and not inside the margin; otherwise inconclusive, including a directional result under the discordant floor.
- Seeds: dataset seed 1 for every cell; model initialisation is the authors' fixed random_state 0.
- No interim looks: the analysis runs once, after all 18 datasets finish.

## Secondary measures

1. Mechanism check: median and minimum per-dataset competence correlation between NUTMEG and the per-subpopulation fit.
2. Paper's ordering: number of datasets with divisiveness 0.6 or more (9 of 18) where NUTMEG's minority accuracy over all items exceeds both MACE's and majority vote's. Expected: 9 of 9.
3. Items without a minority annotator: minority accuracy of each method, and the share of such items that receive NUTMEG's most common label in each dataset (1.0 in all 7 development datasets).
4. Minority accuracy over all items and over unobserved items, by divisiveness, for NUTMEG and the per-subpopulation fit.
5. Majority accuracy difference, NUTMEG minus the per-subpopulation fit, with a 95% t-interval.
6. Difference in correlation with the true competence (1 minus the generated spam rate), NUTMEG minus the per-subpopulation fit, on datasets where the true competence varies (spam 0 gives a constant true competence, so those datasets drop out).
7. Restart identity on the first dataset: NUTMEG refitted with 10 restarts.

## Costs

About 31 s of CPU per dataset with 1 restart (timing preflight), so about 9 CPU minutes for 18 datasets plus one 10-restart refit of NUTMEG (about 2 minutes), about 3 to 5 minutes of wall time on 8 workers when the machine is free. Output under 5 MB. No downloads, no GPU, no paid service.

## Rerun tolerance

The computation is deterministic for a given seed, lockfile and machine, so a clean rerun must give identical per-dataset accuracies; any difference is reported as a finding about determinism. On another machine: primary mean within 0.002 of the first run and the same decision.

## Failure handling

- A dataset that exits non-zero or passes the 3600 s timeout keeps its receipt and is not retried inside the sealed run. The primary endpoint is computed on the finished datasets if at least 16 of 18 finished, with the missing cells named; with fewer, the run is reported as failed, and any rerun needs an AMENDMENT-1.md and a new run directory.
- If the restart-identity check fails on the first dataset, the result stands as registered with 1 restart and the mismatch is reported as a deviation.
- If the seal check fails, the runner refuses to start; a corrected protocol goes in an amendment, never in an edit to this file.

## Validation scope

This tests NUTMEG's released code against an equally informed control inside NUTMEG's own generative story, at one dataset size and annotator layout, with two groups and two labels. It does not test real data such as POPQUORN, within-group variation above 0, more than two groups or labels, unequal spam rates between groups, or the BCC, LFC and D&S baselines. The measures on items without a minority annotator describe the released code's behaviour, not the imputation the paper describes in Section 3.

## Unrun

- The sealed extension, from the toolkit directory with PKG set to the package's absolute path: `python3 -m prt heavy -- $PKG/environment/.venv/bin/python $PKG/scripts/run_cohort.py --stage extension`, then `environment/.venv/bin/python scripts/analyze.py results/extension` from the package root.
- D&S reimplementation and the full 66-cell grid.
- A corrected presence test in predict_unobserved_instances (IDEAS.md, candidate 2).
- Experiment 3 (GPU fine-tuning).
