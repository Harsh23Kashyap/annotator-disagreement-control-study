# Findings: NUTMEG against an equally informed control

Paper: NUTMEG: Separating Signal From Noise in Annotator Disagreement (Ivey, Gauch and Jurgens, arXiv 2507.18890v1), Experiment 1, on a reduced grid of 3 spam rates (0, 0.1, 0.25) by 6 divisiveness rates (0 to 1.0 in steps of 0.2), one synthetic dataset per cell, 18 datasets in total. Code: github.com/jonathanivey/NUTMEG at commit 42613c0, run unmodified. Evidence labels: actual local execution of the sealed protocol, separately implemented local validation, clean rerun on the same machine.

## Primary result

The control is MACE fitted separately on each subpopulation's annotations. On items with at least one minority annotator (342 to 345 of 500 items per dataset), NUTMEG's minority accuracy minus the control's averaged -0.0029 over 18 datasets, with a 95% t-interval of -0.0049 to -0.0009. The half-width is 0.0020, under the registered precision floor of 0.01. The interval lies inside the registered equivalence margin of 0.02, so the registered decision is a tie.

The interval sits below zero. The per-subpopulation fit was ahead on 8 of 18 datasets (6 of 6 at spam rate 0.25, 2 of 6 at spam rate 0.1), equal on 10 of 18 (6 of 6 at spam rate 0) and behind on 0 of 18. Across the cohort, 22 items had exactly one of the two methods right: NUTMEG alone on 2 and the per-subpopulation fit alone on 20. That is under the registered floor of 30 such items for a directional claim, so this run does not claim that either method is better.

## The control beside it

The control gets the same annotations, the same subpopulation labels, the same annotator model and priors, the same updates and the same 1000 iterations as NUTMEG. It differs only in fitting each subpopulation alone.

- Competence estimates: the per-dataset Pearson correlation between the two fits' annotator competence had a median of 0.947 over 18 datasets (registered threshold 0.9) and a minimum of 0.877, at spam rate 0.1 and divisiveness 0.2. The registered mechanism check holds.
- Majority accuracy over all items, NUTMEG minus the control: mean -0.0003, 95% interval -0.0014 to 0.0008, over 18 datasets.
- Correlation with the true competence (1 minus the generated spam rate), NUTMEG minus the control, on the 12 datasets where the true competence varies: mean -0.082, 95% interval -0.104 to -0.060. The per-subpopulation fit's competence estimates tracked the generated values more closely.
- The paper's ordering held: NUTMEG's minority accuracy over all items exceeded both single-label methods (MACE on all annotations, and majority vote) on 9 of 9 datasets at divisiveness 0.6 or more.

## Items with no minority annotator

Items that no minority annotator labelled (155 to 158 of 500 per dataset) are outside the primary endpoint. On these items the released code does not do what the paper describes.

- NUTMEG gave its most common label to every such item in 18 of 18 datasets. Its minority accuracy on them averaged 0.500, against 0.499 for the per-subpopulation fit, 0.499 for MACE and 0.502 for majority vote.
- Why (authored diagnostic): in predict_unobserved_instances the presence test checks an integer index against the subpopulation names, which are strings in Experiment 1, so the test never matches and every such item gets the first label. Section 3 of the paper describes imputing these labels from items with the same estimated labels. This is a difference between the released code and the described method in this setup, not a measured property of the method as described.
- The control takes the majority group's label on these items. Its minority accuracy over all items falls from 0.977 at divisiveness 0 to 0.665 at divisiveness 1.0 (mean of 3 datasets per level), while NUTMEG's stays between 0.814 and 0.827. Over all items NUTMEG is ahead at divisiveness 0.6, 0.8 and 1.0 (0.821, 0.822 and 0.827 against 0.781, 0.723 and 0.665) and behind at 0, 0.2 and 0.4. In this setup, NUTMEG's advantage over all items at high divisiveness comes from the items without a minority annotator, where the two methods use different fallback rules, not from the items both methods can see.

## What failed or deviated

- No dataset failed: 18 of 18 exited 0 and none reached the 3600 s timeout.
- 18 of 18 receipts carry one numpy RuntimeWarning (invalid value in divide) from nutmeg.py line 546, in the path described above.
- Restarts: on the first dataset, 10 restarts gave the same NUTMEG labels as 1 restart, because every restart starts from random_state 0.
- The sealed runner's own outputs list leaves out results/extension/run.json, because a dictionary merge in scripts/run_cohort.py replaces the earlier outputs key. The sealed file was not edited; results/extension-run.json lists the file.

## Checks on the result

- Separately implemented local validation: a validator that imports no producer code recomputed every reported value from the 18 dataset records and matched analysis.json to 1e-12. 25 of 25 checks passed and 10 of 10 planted corruptions were rejected.
- Clean rerun on the same machine and locked environment: 0 differences over 740 dataset fields and 85 analysis fields.
- Baseline fidelity, checked before the seal on 6 development datasets: 35 of 36 comparisons with the released figure data were within 0.06, and the largest gap was 0.068 (MACE minority accuracy at spam 0.25 and divisiveness 0.5).

## Limits

- One synthetic design, drawn from NUTMEG's own generative story: 500 items, 2 labels, 2 groups (120 majority and 30 minority annotators), within-group variability 0 and the same spam rate for both groups. Under these assumptions the likelihood factorizes by subpopulation, which is why a tie was expected. Real data such as POPQUORN was not tested.
- 18 of the paper's 66 grid cells, one dataset per cell.
- The validation works on counts, not per-item labels, because exp1.py saves no per-item predictions. A per-item change that kept every count consistent would pass it.
- The rerun was on the same machine only.
- BCC and LFC could not be rebuilt from the repository, and D&S was not reimplemented, so those baselines are not compared.

## Unrun

- Rerun on another machine (registered tolerance: primary mean within 0.002 and the same decision). From the toolkit directory on that machine: `python3 -m prt heavy -- $PKG/environment/.venv/bin/python -B $PKG/validate/rerun_clean.py`, then the analysis and compare commands listed in results/rerun.json.
- A corrected presence test in predict_unobserved_instances, rerun on the same cohort.
- D&S reimplementation and the full 66-cell grid.
- Within-group variability above 0, more than two groups or labels, unequal spam rates between groups.
- Experiment 3, which fine-tunes models on a GPU.
