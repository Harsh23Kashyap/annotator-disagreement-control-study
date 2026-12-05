# src

exp1.py runs one Experiment 1 dataset: it generates the synthetic annotations with the authors' generator, fits majority vote, MACE, NUTMEG and MACE per subpopulation, and writes per-subpopulation accuracies, paired counts and competence correlations as one JSON record. The authors' code is loaded unmodified from private/code/NUTMEG (MIT, commit 42613c0). This file is sealed in results/freeze.json; do not edit it.
