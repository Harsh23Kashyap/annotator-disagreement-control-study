# Claims

Every sentence and number that may appear on the site or in the email, with its evidence label and source. Values are rounded from the cited fields; the full values are in claims.json's evidence files.

## C1

On items with at least one minority annotator (342 to 345 of 500 items per dataset), NUTMEG's minority accuracy minus that of MACE fitted separately on each subpopulation averaged -0.0029 over 18 datasets, with a 95% t-interval of -0.0049 to -0.0009.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary/interval/mean, results/extension/analysis.json#/primary/interval/lo, results/extension/analysis.json#/primary/interval/hi, results/extension/analysis.json#/primary/interval/n, results/extension-validation.json#/recomputed/items_with_minority_annotator_min_max

## C2

The half-width is 0.0020, under the registered precision floor of 0.01, and the interval lies inside the registered equivalence margin of 0.02, so the registered decision is a tie.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/primary/interval/half_width, results/extension/analysis.json#/primary/precision_floor, results/extension/analysis.json#/primary/margin, results/extension/analysis.json#/primary/decision

## C3

The per-subpopulation fit was ahead on 8 of 18 datasets (6 of 6 at spam rate 0.25, 2 of 6 at spam rate 0.1), equal on 10 of 18 (6 of 6 at spam rate 0) and behind on 0 of 18.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/datasets_per_group_ahead, results/extension-validation.json#/recomputed/datasets_equal, results/extension-validation.json#/recomputed/datasets_nutmeg_ahead, results/extension-validation.json#/recomputed/per_dataset, results/extension-validation.json#/recomputed/per_dataset_order

## C4

Across the cohort, 22 items had exactly one of the two methods right, NUTMEG alone on 2 and the per-subpopulation fit alone on 20, under the registered floor of 30 such items for a directional claim.

- Label: separately implemented local validation
- Evidence: results/extension/analysis.json#/primary/n_discordant_items, results/extension-validation.json#/recomputed/nutmeg_right_only, results/extension-validation.json#/recomputed/per_group_mace_right_only, PROTOCOL.md

## C5

The per-dataset Pearson correlation between the two fits' annotator competence had a median of 0.947 over 18 datasets (registered threshold 0.9) and a minimum of 0.877, at spam rate 0.1 and divisiveness 0.2.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/mechanism_check/median_competence_r, results/extension/analysis.json#/mechanism_check/min_competence_r, results/extension/datasets/s0.1_d0.2_seed1.json#/competence_corr/nutmeg_vs_per_group_mace

## C6

Majority accuracy over all items, NUTMEG minus the per-subpopulation fit: mean -0.0003, 95% interval -0.0014 to 0.0008, over 18 datasets.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary/majority_accuracy_difference

## C7

Correlation with the true competence, NUTMEG minus the per-subpopulation fit, on the 12 datasets where the true competence varies: mean -0.082, 95% interval -0.104 to -0.060.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary/competence_vs_truth_difference

## C8

NUTMEG's minority accuracy over all items exceeded both MACE's and majority vote's on 9 of 9 datasets at divisiveness 0.6 or more, the ordering the paper reports.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/paper_ordering

## C9

On items no minority annotator labelled (155 to 158 of 500 per dataset), NUTMEG gave its most common label to every item in 18 of 18 datasets, with minority accuracy 0.500 against 0.499 for the per-subpopulation fit, 0.499 for MACE and 0.502 for majority vote.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary/nutmeg_unobserved_modal_label_share, results/extension/analysis.json#/secondary/unobserved_minority_accuracy, results/extension-validation.json#/recomputed/items_with_minority_annotator_min_max

## C10

In predict_unobserved_instances the presence test checks an integer index against the subpopulation names, which are strings in Experiment 1, so every such item gets the first label; Section 3 of the paper describes imputing these labels, so this is a difference between the released code and the described method in this setup.

- Label: authored diagnostic
- Evidence: GAP.md, results/extension/receipts

## C11

Over all items the per-subpopulation fit's minority accuracy falls from 0.977 at divisiveness 0 to 0.665 at divisiveness 1.0 (mean of 3 datasets per level), while NUTMEG's stays between 0.814 and 0.827.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary/by_divisiveness

## C12

Over all items NUTMEG is ahead at divisiveness 0.6, 0.8 and 1.0 (0.821, 0.822 and 0.827 against 0.781, 0.723 and 0.665) and behind at 0, 0.2 and 0.4, so its advantage over all items at high divisiveness comes from the items without a minority annotator.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary/by_divisiveness, results/extension/analysis.json#/primary/interval/mean

## C13

18 of 18 datasets exited 0 and none reached the 3600 s timeout; 18 of 18 receipts carry one numpy RuntimeWarning (invalid value in divide) from nutmeg.py line 546.

- Label: actual local execution
- Evidence: results/extension/run.json#/failed, results/extension/receipts, PROTOCOL.md

## C14

On the first dataset, 10 restarts gave the same NUTMEG labels as 1 restart.

- Label: actual local execution
- Evidence: results/extension/datasets/s0_d0_seed1.json#/restart_check

## C15

A validator that imports no producer code recomputed every reported value from the 18 dataset records and matched analysis.json to 1e-12; 25 of 25 checks passed and 10 of 10 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C16

A clean rerun on the same machine and locked environment found 0 differences over 740 dataset fields and 85 analysis fields.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/differences, results/rerun.json#/n_dataset_fields_compared, results/rerun.json#/n_analysis_fields_compared

## C17

Before the seal, 35 of 36 comparisons with the released figure data on 6 development datasets were within 0.06, and the largest gap was 0.068.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md

## C18

The design covers 18 of the paper's 66 grid cells, one synthetic dataset each, with 500 items, 2 labels and 2 groups of 120 and 30 annotators; real data such as POPQUORN was not tested.

- Label: actual local execution
- Evidence: PROTOCOL.md, SELECTION.md

## C19

For each of the 18 datasets, the case explorer shows counts from that dataset's record in the sealed run: of 500 items, 342 to 345 had a minority annotator and 155 to 158 had none; on the first group, how many items NUTMEG and the per-subpopulation fit gave the right minority label and how many only one of them got right; on the second group, how many items each method labelled 0 and 1 and how many it got right; and the per-dataset correlation between the two fits' annotator competence, 0.877 to 0.998.

- Label: actual local execution
- Evidence: results/extension/datasets/ (all 18 dataset records), results/extension-validation.json#/passed

## C20

Minority accuracy over all 500 items, mean of 3 datasets per divisiveness level (0, 0.2, 0.4, 0.6, 0.8 and 1.0): NUTMEG 0.814, 0.817, 0.817, 0.821, 0.822 and 0.827; the per-subpopulation fit 0.977, 0.919, 0.861, 0.781, 0.723 and 0.665.

- Label: actual local execution
- Evidence: results/extension/analysis.json#/secondary/by_divisiveness
