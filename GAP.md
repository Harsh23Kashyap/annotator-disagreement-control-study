# Gap: NUTMEG Experiment 1

## Demonstrated

On synthetic data drawn the way NUTMEG's model assumes (150 annotators split 120 majority and 30 minority, 500 binary items, 5 labels per item, at most 20 items per annotator, each annotator's spam rate drawn from Beta(r, 1 minus r), a share of divisive items on which the two groups hold opposite true labels, no within-group variation), Figure 4 shows NUTMEG holding majority accuracy at 0.97 or more and minority accuracy between 0.77 and 0.85 in every cell, while the single-label baselines' minority accuracy falls with divisiveness to between 0.000 and 0.120 at divisiveness 1 (released figure data, 66 cells, one dataset per cell, no repeated draws and no intervals). Assumptions: every annotator carries a known, discrete subpopulation label; each subpopulation has one true label per item; spammers pick labels from a per-annotator distribution.

## Reproducible here

- The generator, MACE and NUTMEG are released under MIT in plain Python and run on a CPU. A timing preflight on one dataset (1 restart, 1000 iterations) took 5.3 s to generate, 5.8 s for MACE, 8.9 s for NUTMEG and 11.2 s for MACE fitted per subpopulation (actual local execution, results/dev/timing/).
- The plotted numbers are released (results/figure_data/exp1_comparison.csv, 396 rows), so a regenerated slice can be compared cell by cell.
- Not reproducible here: BCC and LFC (their outputs were read from files on the authors' server and the code that made them is not released), D&S (not reimplemented at quick depth), and Experiment 3 (GPU fine-tuning).

## Weakness

1. The control is less informed than the method. All five baselines output one label per item and never see the subpopulation labels NUTMEG receives. Under NUTMEG's generative model each annotator belongs to one subpopulation and each subpopulation's truth has its own uniform prior, so the likelihood factorizes by subpopulation, and MACE fitted separately on each subpopulation's annotations fits that factorized model. Figure 4 therefore cannot separate "uses the group labels" from "models groups jointly". The code is not exactly the factorized model: nutmeg.py normalizes each annotation's posterior by a mixture over subpopulations weighted by their share of the item's annotations (instance_marginals), so whether the two fits agree is an empirical question.
2. Items with no minority annotator. With 30 of 150 annotators in the minority and 5 annotators per item, about 32% of items get no minority label (176 of 500 in the timing preflight). Section 3 describes imputing these from items with the same estimated labels. In predict_unobserved_instances the presence test checks the integer index i against the subpopulation names (`i in x`), which is False for the string names Experiment 1 uses, so the averages become 0/0 (the run prints "invalid value encountered in divide") and argmax returns the first label for every such item. In the timing preflight all 176 such items got the same minority label, with accuracy 0.483 on them (authored diagnostic on one development dataset). The released figure data fits this reading: at divisiveness 0 and spam 0 NUTMEG's minority accuracy is 0.854 while MACE's is 1.000, and NUTMEG's minority accuracy does not rise as divisiveness falls (released-output replay).
3. One dataset per cell and no intervals, so cell-to-cell noise and method differences are not separated.
4. Within-group variation is set to 0, the condition the paper's Limitations section names as the main gap with real data.

## Prior work

NUTMEG extends MACE (Hovy et al., NAACL 2013). In the sections read, the paper's Experiment 1 baselines are majority vote, D&S, MACE, LFC and BCC, all single-label. Experiment 3 has a disaggregated multi-annotator baseline (Mostafazadeh Davani et al., TACL 2022), which is a model-training baseline and not a truth-inference method. No per-subpopulation fit of an existing truth-inference model appears in the paper. Later work was not searched (quick depth).

## Outcomes

- Useful: on items with a minority annotator, MACE fitted per subpopulation matches NUTMEG's minority accuracy within 0.02 (the Experiment 1 gain is then attributable to the group labels, and a simpler equally informed control reaches it), or one of the two beats the other by more than 0.02 (the mixture normalizer then helps or costs accuracy).
- Tie: the equivalence result above; it is a finding, not a failure.
- Failure: the regenerated slice does not reproduce the Figure 4 pattern (stop and report), or the interval is wider than the precision floor or straddles a margin (inconclusive).
