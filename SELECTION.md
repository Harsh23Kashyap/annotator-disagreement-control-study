# Paper selection

Checked 2026-12-02. Selection rule for this package: shortlist at most two papers from the professor's recent publications, prefer a released annotated or generated dataset analysed with classical methods on a CPU, and take the first paper that passes the feasibility gate. Candidates were drawn from the publication list on the professor's lab page (http://jurgens.people.si.umich.edu/), which links this paper and its repository.

## Candidate 1: NUTMEG: Separating Signal From Noise in Annotator Disagreement

- Venue and year: arXiv 2507.18890v1, posted 25 July 2025, cs.CL. The repository README cites it as a paper in the Proceedings of EMNLP 2025; that venue was not checked against the ACL Anthology in this stage.
- Authors and the professor's position: Jonathan Ivey (University of Arkansas), Susan Gauch (University of Arkansas), David Jurgens (University of Michigan), from the author block of the arXiv LaTeX source. Jurgens is the third and last of 3 authors.
- Open access: https://arxiv.org/abs/2507.18890v1, license CC BY 4.0 (arXiv abstract page).
- Code: https://github.com/jonathanivey/NUTMEG, commit 42613c037ade637c822f91d9ffea4b60bac9af6d (2026-02-12). LICENSE file read: MIT License, copyright 2025 Jonathan Ivey. Plain Python implementation on numpy, pandas, scipy, attrs and tqdm; the experiment scripts add scikit-learn. A Cython build is on PyPI as cy-nutmeg 0.1.4 with one prebuilt wheel (CPython 3.13, macOS 15 arm64) and no license in its PyPI metadata.
- Data: Experiments 1 and 2 use synthetic annotations from the released generator (synthetic_data_generator.py, MIT), so no external dataset is needed. Experiment 3 uses the POPQUORN dataset; its license was not checked because that experiment is out of scope here (see the gate).

### Feasibility gate

| Check | Result | Evidence |
|---|---|---|
| Authorship | pass | Last author with a University of Michigan affiliation in the paper's author block |
| Access | pass | arXiv PDF and LaTeX source bundle, CC BY 4.0 |
| Artifact | pass | MIT code with the Experiment 1 generation and comparison scripts, plus released figure data for every plotted experiment (results/figure_data, 7 CSV files) |
| Data | pass | Experiment 1 data is generated locally by the released generator |
| Compute fit | pass, estimated, not timed | Appendix A: "NUTMEG runs entirely on CPU". The README says the Cython build runs about 500 times faster than the plain Python one and averages 3.4 s per 10,000-item dataset. Linear scaling gives about 85 s per plain Python NUTMEG fit on a 500-item dataset. A reduced grid of 3 spam rates by 6 divisiveness rates (18 of the paper's 66 cells), fitting NUTMEG and MACE in each cell, is about 51 CPU minutes, or about 7 minutes on 8 worker processes (this laptop has 14 cores, 10 of them performance cores). Twice that estimate still fits 15 minutes per run. The full 66-cell grid would take about 23 minutes on 8 processes with the plain Python build. |
| Scale | pass | The paper's own scale (150 annotators, 500 items, 5 labels per item) fits a laptop. The reduced grid keeps both ends of each axis, where Figure 4 shows the largest gap between NUTMEG and the single-label methods. |

Parts not reproducible here: the BCC, LFC and D&S outputs in Experiment 1 were read from precomputed files (named zheng_out_*) on a server path, and the code that produced them is not in the repository (D&S and majority vote are short to reimplement; BCC and LFC are left out). Experiment 3 fine-tunes 149M-parameter ModernBERT models on an NVIDIA RTX A6000 GPU (Appendix A), outside a CPU budget.

### Substance scores

| Criterion | Score | Reason |
|---|---|---|
| Scientific value | 22 of 30 | A clear, testable claim: per-subpopulation truth recovery beats single-label aggregation when groups disagree. The synthetic data is drawn the way NUTMEG's model assumes (non-spammers give their group's true label, spammers label at random), so part of the headline result follows by construction. |
| Centrality | 21 of 25 | Jurgens is last author and lists NUTMEG among his lab's software. Annotator disagreement by demographic group is a recurring topic of his group: Experiment 3 uses POPQUORN, released by Pei and Jurgens (LAW 2023, https://doi.org/10.18653/v1/2023.law-1.25). |
| Headroom | 15 of 20 | The generator has an individual_variability parameter (commented as how often an annotator's genuine opinion varies) that Experiment 1 sets to 0 for both groups, and all five reported baselines infer one label per item. A per-group baseline and nonzero individual variability are both open. |
| Scale invariance | 13 of 15 | The experiment already runs at laptop scale; the reduced grid changes only the number of grid cells, not the dataset size. |
| Application and fit | 9 of 10 | Computational social science and NLP, classical Bayesian inference, CPU only, pip packages, no paid API, no LLM generation. |
| Total | 80 of 100 | |

## Candidate 2

Not examined. Candidate 1 passed the gate, and the selection rule stops at the first pass.

## Chosen paper

Chosen paper: NUTMEG: Separating Signal From Noise in Annotator Disagreement (Ivey, Gauch and Jurgens, arXiv 2507.18890v1).

Result to reproduce: Experiment 1 (Figure 4), the accuracy of each method at recovering the majority and the minority subpopulation's true label on synthetic data across spam rates and divisiveness rates, run on a reduced grid with NUTMEG, MACE, majority vote and a local D&S.

Why it won: it was the first candidate examined and it passed every gate check. The experiment is classical Bayesian inference on a CPU with MIT code and locally generated data, and its topic is central to the professor's group.
