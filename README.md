# NUTMEG against a per-subpopulation control

An independent check of one experiment from NUTMEG: Separating Signal From Noise in Annotator Disagreement (Jonathan Ivey, Susan Gauch and David Jurgens, arXiv 2507.18890v1, CC BY 4.0). It reruns the paper's Experiment 1 with the authors' released code and adds one control the paper does not report.

## The question

NUTMEG recovers one true label per annotator subpopulation, and in the paper's Experiment 1 it beats methods that infer one label per item. Does that gain need NUTMEG's joint model, or does an equally informed baseline match it? The control here is MACE fitted separately on each subpopulation's annotations, with the same annotations, subpopulation labels, annotator model, priors, updates and 1000 iterations as NUTMEG.

## The finding

- On items with at least one minority annotator (342 to 345 of 500 items per dataset), NUTMEG's minority accuracy minus the control's averaged -0.0029 over 18 datasets, with a 95% t-interval of -0.0049 to -0.0009. The interval lies inside the registered equivalence margin of 0.02, so the registered decision is a tie.
- The interval sits below zero: the control was ahead on 8 of 18 datasets, equal on 10 and behind on 0. Only 22 items had exactly one method right (NUTMEG alone on 2, the control alone on 20). That is under the registered floor of 30 for a directional claim, so no direction is claimed.
- The paper's ordering held: NUTMEG's minority accuracy over all items exceeded MACE on all annotations and majority vote on 9 of 9 datasets at divisiveness 0.6 or more.
- On items that no minority annotator labelled (155 to 158 of 500 per dataset), the released code gave every item NUTMEG's most common label in 18 of 18 datasets, while Section 3 of the paper describes imputation. In this setup NUTMEG's lead over all items at high divisiveness comes from these items. This is a difference between the released code and the described method, not a measured property of the method as described.

FINDINGS.md, CLAIMS.md and claims.json give every number with its source file.

## What was done

- Reproduced: Experiment 1 (Figure 4) on a reduced grid of 3 spam rates (0, 0.1, 0.25) by 6 divisiveness rates (0 to 1.0 in steps of 0.2), one synthetic dataset per cell, with the generator, NUTMEG and MACE from the authors' code at commit 42613c0, run unmodified. Before the protocol was sealed, 35 of 36 comparisons with the released figure data on 6 development datasets were within 0.06 (BASELINE_FIDELITY.md).
- Extended and measured: the per-subpopulation control, the registered primary endpoint and mechanism check (PROTOCOL.md, sealed in results/freeze.json before the run), and the items with no minority annotator.
- Checked: a validator that imports no producer code recomputed every reported value from the 18 dataset records (25 of 25 checks passed, 10 of 10 planted corruptions rejected). A clean rerun on the same machine gave 0 differences over 740 dataset fields and 85 analysis fields.
- The application (website/): a 3 by 6 grid of the 18 datasets with per-dataset counts for both methods, a compare control, a step-through of the divisiveness levels, one chart with a table of its values, and a JSON export that website/tools/check_export.py checks against the dataset records.

## How to run

Needs uv 0.11 or later, Python 3.13 (uv can install it), Node.js with npm for the site, and network access for the first install. No GPU, no Docker, no credentials. Commands run from the repository root unless a step says otherwise.

1. Get the authors' code at the pinned commit, then check the files against the sha256 values in FEASIBILITY.md:
   ```
   git clone https://github.com/jonathanivey/NUTMEG private/code/NUTMEG
   git -C private/code/NUTMEG checkout 42613c037ade637c822f91d9ffea4b60bac9af6d
   ```
2. Build the environment from the lockfile:
   ```
   cd environment && UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --python 3.13 --frozen
   ```
3. Validate the saved run (prints a summary, writes nothing):
   ```
   environment/.venv/bin/python -B validate/validate_extension.py --dry-run
   ```
4. Tests, the sealed runner, the analysis and the clean rerun: `environment/.venv/bin/python -m pytest tests -q` runs 14 tests. scripts/run_cohort.py, scripts/analyze.py and validate/rerun_clean.py (and the tests, which load the first two) import receipt and seal helpers from a research toolkit expected two folders above this one. That toolkit is not part of this release, so these steps run only in the original working copy. The rerun commands are listed in results/rerun.json; they write into results/rerun-clean/ and results/rerun.json, so run them in a separate copy to keep the saved records.
5. Site:
   ```
   cd website && npm ci && npm run build && npm run check && npm run preview
   ```
   `npm run check` compares every case, chart value and claim in dist/data.json with claims.json and the dataset records. The preview binds to 127.0.0.1. Set SITE_BASE to the path a host serves the site under before building (default: relative paths).

## Evidence labels

Each claim in CLAIMS.md carries one label: actual local execution (the sealed run), separately implemented local validation, clean rerun (same machine), authored diagnostic (the reading of the presence test in the released code) or locally QA checked (the site). Not done yet: a rerun on another machine, and the hosted site (awaiting deployment).

## Limits

- One synthetic design drawn from NUTMEG's own generative story: 500 items, 2 labels, 2 groups (120 majority and 30 minority annotators), within-group variability 0 and the same spam rate for both groups. Under these assumptions the likelihood factorizes by subpopulation, so a tie was expected. Real data such as POPQUORN was not tested.
- 18 of the paper's 66 grid cells, one dataset per cell.
- The validation works on counts, not per-item labels, because src/exp1.py saves no per-item predictions.
- The rerun ran on the same machine only.
- BCC, LFC and D&S were not compared: BCC and LFC cannot be rebuilt from the repository, and D&S was not reimplemented.

## Licenses and credits

- This study's code, records and site: MIT (LICENSE).
- The paper (CC BY 4.0) is summarized in our own words; no text or figure is copied. The authors' code (MIT, copyright 2025 Jonathan Ivey) is not redistributed here; step 1 clones it.
- Details, including the Python and build-tool licenses: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

## Assistance and affiliation

This study was carried out with AI coding assistants. Every number in FINDINGS.md and CLAIMS.md traces to a saved output under results/.

It is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
