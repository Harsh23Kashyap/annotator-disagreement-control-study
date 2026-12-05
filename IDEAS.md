# Ideas

## Candidates

1. Equally informed control. Fit MACE separately on each subpopulation's annotations and compare its minority accuracy with NUTMEG's on items that have a minority annotator. Cheap (one extra MACE fit per subpopulation per dataset) and it tests the paper's central comparison.
2. Items with no minority annotator. Measure NUTMEG's minority accuracy on items no minority annotator labelled, against a stated fallback (take the majority's label), across divisiveness. A follow-up would correct the presence test in predict_unobserved_instances and rerun; that edits the authors' code and is left for later.
3. Within-group variation. Raise the generator's individual_variability from 0 to 0.1 and 0.2 and track minority accuracy and the competence correlation. Prediction: annotators who vary look like spammers, so estimated competence and minority accuracy both fall.
4. Inferred groups. Cluster annotators by labelling behaviour, feed the clusters to NUTMEG in place of the true groups, and measure the accuracy lost (the paper's third stated limitation).

## Novelty check

Not searched (quick depth). Closest paper met in the reading: MACE (Hovy, Berg-Kirkpatrick, Vaswani and Hovy, "Learning Whom to Trust with MACE", NAACL 2013, https://aclanthology.org/N13-1132/); candidate 1 runs that model once per subpopulation. The NUTMEG paper's own disaggregated baseline (Mostafazadeh Davani, Diaz and Prabhakaran, TACL 2022, https://doi.org/10.1162/tacl_a_00449) is used only in Experiment 3 as a training setup, not as a truth-inference control in Experiment 1.

## Chosen hypothesis

Candidate 1, with candidate 2 as a secondary measure.

Hypothesis: in Experiment 1's design, on items with at least one minority annotator, NUTMEG's minority accuracy equals that of MACE fitted per subpopulation within 0.02 absolute (mean paired difference over datasets, 95% interval inside the margin).

Mechanism: the generative model factorizes by subpopulation, so the information that lifts NUTMEG above single-label methods is the group label itself; the per-subpopulation fit uses the same labels and the same annotator model. Mechanism check: the per-dataset Pearson correlation between NUTMEG's and the per-subpopulation fit's annotator competence estimates; a median of 0.9 or more means both fits rank the same annotators as reliable.

Outcomes that can be told apart:

- Tie: interval inside (minus 0.02, plus 0.02). The gain is attributable to the group labels.
- NUTMEG better: interval above 0 and not inside the margin. Joint normalization adds accuracy.
- Per-subpopulation MACE better: interval below 0 and not inside the margin. The mixture normalizer costs accuracy.
- Inconclusive: anything else, or a half-width above 0.01.

One development dataset was seen before this was written (timing preflight, seed 9000: 0.895 for NUTMEG against 0.898, competence correlation 0.933); it is logged in results/exposure-ledger.md and is not part of the evaluation cohort.
