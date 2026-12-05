# Baseline fidelity: NUTMEG Experiment 1 (Figure 4)

Reported, Ours and Tolerance were written on 2026-12-02 before the development-slice baseline ran. One timing preflight ran before this file was written (seed 9000, spam 0.25, divisiveness 0.5, 1 restart; logged in results/exposure-ledger.md); its scores were seen.

## Reported

Figure 4 of arXiv 2507.18890v1 (Experiment 1): accuracy of each method against the majority and the minority subpopulation's true label, on synthetic data (500 binary items, 150 annotators, 80% majority and 20% minority, 5 labels per item, at most 20 items per annotator), over spam rates 0 to 0.25 and divisiveness rates 0 to 1. The plotted numbers are released as results/figure_data/exp1_comparison.csv in the repository at commit 42613c0 (396 rows, one dataset per cell). Released values at the six cells of the development slice:

| Spam | Divisiveness | NUTMEG majority | NUTMEG minority | MACE majority | MACE minority | Majority vote majority | Majority vote minority |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 1.000 | 0.854 | 1.000 | 1.000 | 1.000 | 1.000 |
| 0 | 0.5 | 1.000 | 0.808 | 1.000 | 0.530 | 0.966 | 0.564 |
| 0 | 1.0 | 1.000 | 0.832 | 1.000 | 0.000 | 0.936 | 0.064 |
| 0.25 | 0 | 0.974 | 0.772 | 0.996 | 0.996 | 0.990 | 0.990 |
| 0.25 | 0.5 | 0.984 | 0.798 | 0.992 | 0.550 | 0.946 | 0.580 |
| 0.25 | 1.0 | 0.986 | 0.782 | 0.982 | 0.018 | 0.880 | 0.120 |

The paper's text adds that NUTMEG's minority accuracy drops by 4.22% on average as spam rises from 0 to 25%; the released CSV gives 0.8345 and 0.7924 (difference 0.0421) over the 11 divisiveness cells.

## Ours

- Code: the authors' generator, MACE and NUTMEG, unmodified, called from src/exp1.py with the settings of experiments/generate_exp1_data.py and experiments/run_exp1_comparison.py (n_iter 1000, default 10 restarts, majority vote as the rounded mean label).
- Data: regenerated locally. The released repository has no synthetic datasets (the scripts wrote them to a server path) and the generator is unseeded, so the datasets cannot be the same draws. We seed numpy and Python's random with a development seed (9001) per dataset.
- Slice: 6 of the 66 cells (spam 0 and 0.25 by divisiveness 0, 0.5 and 1.0), one dataset each.
- Methods left out: BCC, LFC and D&S (their outputs came from precomputed server files; D&S is not reimplemented at quick depth).
- Added check: each dataset also refits NUTMEG with 1 restart. Reading of nutmeg.py: _initialize draws with random_state=0 on every restart, so all 10 restarts start from the same point and should give the same labels.
- Command: `cd toolkit && python3 -m prt heavy -- environment/.venv/bin/python scripts/run_cohort.py --stage dev --cells 0:0,0:0.5,0:1,0.25:0,0.25:0.5,0.25:1 --seeds 9001 --restarts 10 --restart-check --workers 6 --out results/dev/baseline` (paths absolute in the receipt).

## Tolerance

Stated before running:

1. Per cell, per method and per group, |ours minus released| at most 0.06 for NUTMEG, MACE and majority vote (36 comparisons). Reason: different random draws. The binomial standard deviation of an accuracy near 0.8 on 500 items is 0.018, and the share of items with no minority annotator (about 32% expected from 30 of 150 annotators and 5 annotators per item) also varies between datasets.
2. Ordering at divisiveness 1.0, both spam levels: NUTMEG minority accuracy exceeds MACE's and majority vote's minority accuracy by at least 0.5.
3. Pattern at divisiveness 0, both spam levels: NUTMEG minority accuracy below 0.90 while MACE minority accuracy is at least 0.95 (released: 0.854 and 0.772 against 1.000 and 0.996).
4. Restart identity: NUTMEG labels with 10 restarts equal those with 1 restart in all 6 datasets. This does not decide the verdict; it decides whether the sealed run may use 1 restart.

Verdict rule: within tolerance if check 1 holds for at least 34 of 36 comparisons with none above 0.10, and checks 2 and 3 hold.

## Verdict

Within tolerance (actual local execution, 2026-12-02; 6 datasets, seed 9001, 10 restarts, 1000 iterations; about 6 minutes per dataset on 6 parallel workers sharing the machine; records in results/dev/baseline/datasets/; receipts in results/dev/baseline/receipts/ are copies with the absolute package path replaced by $PKG, and the original receipts are kept outside the public tree). The records were produced by src/exp1.py with sha256 6a9c36a1fb7073f2a4a8d79125494f9e19bdd84fd80a10d24a739eed7b8ba713. After the run, src/exp1.py and scripts/run_cohort.py were changed only in path handling (package-relative paths in receipts and in printed warnings); the sealed hashes are in results/freeze.json.

| Spam | Divisiveness | NUTMEG majority | NUTMEG minority | MACE majority | MACE minority | Majority vote majority | Majority vote minority |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 1.000 | 0.820 | 1.000 | 1.000 | 1.000 | 1.000 |
| 0 | 0.5 | 1.000 | 0.820 | 1.000 | 0.512 | 0.982 | 0.530 |
| 0 | 1.0 | 1.000 | 0.826 | 1.000 | 0.000 | 0.950 | 0.050 |
| 0.25 | 0 | 0.982 | 0.786 | 0.996 | 0.996 | 0.982 | 0.982 |
| 0.25 | 0.5 | 0.992 | 0.784 | 0.996 | 0.482 | 0.920 | 0.534 |
| 0.25 | 1.0 | 0.986 | 0.790 | 0.986 | 0.014 | 0.878 | 0.122 |

1. 35 of 36 comparisons within 0.06 of the released values; the largest gap is MACE minority accuracy at spam 0.25 and divisiveness 0.5 (0.482 against 0.550, 0.068), below the 0.10 cap.
2. At divisiveness 1.0, NUTMEG's minority accuracy exceeds MACE's by 0.826 and 0.776 and majority vote's by 0.776 and 0.668 (spam 0 and 0.25).
3. At divisiveness 0, NUTMEG minority accuracy is 0.820 and 0.786 while MACE's is 1.000 and 0.996.
4. NUTMEG labels with 10 restarts equal those with 1 restart in 6 of 6 datasets, so the sealed run uses 1 restart.

Also seen: in all 6 datasets NUTMEG gave the same minority label to every item without a minority annotator (177 of 177 items at spam 0, 151 of 151 at spam 0.25), with minority accuracy 0.492 to 0.508 on those items, while on items with a minority annotator its minority accuracy was 0.908 to 1.000. This is the footprint described in GAP.md, Weakness 2.
